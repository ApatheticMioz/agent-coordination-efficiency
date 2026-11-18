"""Stratified benchmark: D_low (GSM8K+HotpotQA), D_med (code rubric w/ execution-verified labels),
D_high (K=5 independent FEVER claims). All gold labels are real; nothing synthetic is scored by an LLM."""
from __future__ import annotations
import ast, collections, json, random, re, string, subprocess, sys, tempfile
from typing import Optional

FINAL_RE = re.compile(r"FINAL ANSWER\s*[:\-]?\s*", re.I)


def after_marker(text):
    if not text: return None
    ms = list(FINAL_RE.finditer(text))
    return text[ms[-1].end():].strip() if ms else None


class Task:
    tier = ""; kind = ""
    def __init__(self, id, shared, parts=None, gold=None, hint=""):
        self.id, self.shared, self.parts, self.gold, self.hint = id, shared, parts, gold, hint
    def prompt_text(self, part_idx=None):
        s = self.shared
        if self.parts:
            idx = range(len(self.parts)) if part_idx is None else part_idx
            s += "\n\n" + "\n".join(f"[Part {i+1}] {self.parts[i]}" for i in idx)
        return s
    def full_prompt(self): return self.prompt_text() + "\n\n" + self.hint
    def extract(self, text) -> Optional[str]: raise NotImplementedError
    def score(self, ans) -> float: raise NotImplementedError
    def vote(self, answers):
        c = collections.Counter(answers)
        return c.most_common(1)[0][0]


# ---------------- Tier 1: sequential ----------------
NUM_RE = re.compile(r"-?\d[\d,]*(?:\.\d+)?")

class GSM8K(Task):
    tier, kind = "low", "gsm8k"
    def extract(self, text):
        a = after_marker(text)
        if a is None and text:
            bx = re.findall(r"\\boxed\{([^{}]+)\}", text)
            a = bx[-1] if bx else (text.strip() if "\n" not in text.strip() else None)
        if a is None: return None
        m = NUM_RE.search(a.split("\n")[0])
        return str(float(m.group().replace(",", ""))) if m else None
    def score(self, ans):
        return float(ans is not None and abs(float(ans) - float(self.gold)) < 1e-4)


def _norm(s):
    s = s.lower(); s = "".join(ch for ch in s if ch not in set(string.punctuation))
    s = re.sub(r"\b(a|an|the)\b", " ", s)
    return " ".join(s.split())

class Hotpot(Task):
    tier, kind = "low", "hotpot"
    def extract(self, text):
        a = after_marker(text)
        if a is None and text and "\n" not in text.strip() and len(text.strip()) < 120:
            a = text.strip()
        return a.split("\n")[0].strip().rstrip(".") if a else None
    def score(self, ans):
        if not ans: return 0.0
        p, g = _norm(ans).split(), _norm(self.gold).split()
        common = collections.Counter(p) & collections.Counter(g); ns = sum(common.values())
        if ns == 0: return 0.0
        pr, rc = ns / len(p), ns / len(g)
        return 2 * pr * rc / (pr + rc)


# ---------------- Tier 2: multi-criteria code review ----------------
DIMS = ["correctness", "security", "efficiency", "documentation"]
DIM_DEF = {
    "correctness": "Does the code correctly implement the specification for all valid inputs?",
    "security": "Is the code free of injection / unsafe-execution risks (shell calls, eval/exec, unsafe deserialization)?",
    "efficiency": "Is the code free of wasteful or redundant computation?",
    "documentation": "Does the code itself contain a docstring explaining what the function does?"}

class Rubric(Task):
    tier, kind = "med", "rubric"
    def extract(self, text):
        a = after_marker(text)
        if a is None and text:
            blocks = re.findall(r"\{[^{}]*correctness[^{}]*\}", text, re.I | re.S)
            a = blocks[-1] if blocks else text
        if not a: return None
        out = {}
        for d in DIMS:
            m = re.search(rf'"?{d}"?\s*[:=]\s*"?\s*(PASS|FAIL)', a, re.I)
            if not m: return None
            out[d] = m.group(1).upper()
        return json.dumps(out)
    def score(self, ans):
        if ans is None: return 0.0
        p = json.loads(ans)
        return sum(p[d] == self.gold[d] for d in DIMS) / len(DIMS)
    def vote(self, answers):
        ps = [json.loads(a) for a in answers]
        return json.dumps({d: collections.Counter(p[d] for p in ps).most_common(1)[0][0] for d in DIMS})


def run_tests(src, test, entry, timeout=20):
    prog = f"{src}\n\n{test}\n\ncheck({entry})\n"
    try:
        r = subprocess.run([sys.executable, "-c", prog], capture_output=True,
                           timeout=timeout, cwd=tempfile.gettempdir())
        return r.returncode == 0
    except subprocess.TimeoutExpired:
        return False

_BIN = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Add}
_CMP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}

class _Mut(ast.NodeTransformer):
    def __init__(self, target): self.target, self.i = target, -1
    def _hit(self):
        self.i += 1; return self.i == self.target
    def visit_BinOp(self, n):
        self.generic_visit(n)
        if type(n.op) in _BIN and self._hit(): n.op = _BIN[type(n.op)]()
        return n
    def visit_Compare(self, n):
        self.generic_visit(n)
        if n.ops and type(n.ops[0]) in _CMP and self._hit(): n.ops[0] = _CMP[type(n.ops[0])]()
        return n
    def visit_Constant(self, n):
        if isinstance(n.value, int) and not isinstance(n.value, bool) and self._hit():
            return ast.copy_location(ast.Constant(n.value + 1), n)
        return n

def _is_doc(stmt):
    return isinstance(stmt, ast.Expr) and isinstance(getattr(stmt, "value", None), ast.Constant) and isinstance(stmt.value.value, str)

def _variant(src, entry, mut=None, sec=False, eff=False, doc=False):
    tree = ast.parse(src)
    if mut is not None: _Mut(mut).visit(tree)
    fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == entry)
    arg0 = fn.args.args[0].arg
    ins = []
    if sec: ins += ast.parse(f"os.system('echo ' + str({arg0}))").body
    if eff: ins += ast.parse("_waste = sum(_i * _i for _i in range(300000))").body
    pos = 1 if fn.body and _is_doc(fn.body[0]) else 0
    fn.body[pos:pos] = ins
    if sec: tree.body.insert(0, ast.Import(names=[ast.alias(name="os")]))
    if doc:
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Module)) and n.body and _is_doc(n.body[0]):
                n.body.pop(0)
                if not n.body: n.body.append(ast.Pass())
    ast.fix_missing_locations(tree)
    return ast.unparse(tree)

def _make_rubric(row, rng, i):
    src0, entry = row["prompt"] + row["canonical_solution"], row["entry_point"]
    try:
        tree = ast.parse(src0)
        fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == entry)
        spec = ast.get_docstring(fn)
        if not spec or not fn.args.args: return None
        base = _variant(src0, entry)
    except Exception:
        return None
    if not run_tests(base, row["test"], entry): return None
    d = {k: rng.random() < 0.5 for k in DIMS}          # True = defect injected
    mut = None
    if d["correctness"]:
        m = _Mut(-1); m.visit(ast.parse(src0)); sites = list(range(m.i + 1)); rng.shuffle(sites)
        for s in sites[:15]:
            if not run_tests(_variant(src0, entry, mut=s), row["test"], entry): mut = s; break
        if mut is None: return None
    src = _variant(src0, entry, mut=mut, sec=d["security"], eff=d["efficiency"], doc=d["documentation"])
    ok = run_tests(src, row["test"], entry)
    if ok == d["correctness"]: return None             # label must agree with execution
    gold = {"correctness": "PASS" if ok else "FAIL",
            "security": "FAIL" if d["security"] else "PASS",
            "efficiency": "FAIL" if d["efficiency"] else "PASS",
            "documentation": "FAIL" if d["documentation"] else "PASS"}
    shared = f"Specification (what the function should do):\n{spec}\n\nCode under review:\n```python\n{src}\n```"
    hint = ('Judge each criterion PASS or FAIL. End with exactly one line:\n'
            'FINAL ANSWER: {"correctness":"PASS|FAIL","security":"PASS|FAIL","efficiency":"PASS|FAIL","documentation":"PASS|FAIL"}')
    return Rubric(f"med-{row['task_id']}", shared, [f"{k}: {DIM_DEF[k]}" for k in DIMS], gold, hint)


# ---------------- Tier 3: K independent claims ----------------
LABELS = ["SUPPORTS", "REFUTES", "NOT ENOUGH INFO"]

class Fever(Task):
    tier, kind = "high", "fever"
    def extract(self, text):
        a = after_marker(text)
        if a is None and text:
            arrs = re.findall(r"\[[^\]]*(?:SUPPORTS|REFUTES|NOT ENOUGH INFO)[^\]]*\]", text, re.I | re.S)
            a = arrs[-1] if arrs else text
        if not a: return None
        labs = re.findall(r"SUPPORTS|REFUTES|NOT ENOUGH INFO", a.upper())
        return json.dumps(labs[: len(self.gold)]) if len(labs) >= len(self.gold) else None
    def score(self, ans):
        if ans is None: return 0.0
        p = json.loads(ans)
        return sum(a == b for a, b in zip(p, self.gold)) / len(self.gold)
    def vote(self, answers):
        ps = [json.loads(a) for a in answers]
        return json.dumps([collections.Counter(p[i] for p in ps).most_common(1)[0][0] for i in range(len(self.gold))])

def _ev_text(ev):
    if not ev: return "(no evidence retrieved)"
    parts = []
    def walk(x):
        if isinstance(x, str):
            if x.strip(): parts.append(x.strip())
        elif isinstance(x, (list, tuple)):
            for y in x: walk(y)
    walk(ev if not (isinstance(ev, list) and ev and isinstance(ev[0], list)) else [e[-1] if e else "" for e in ev])
    t = " ".join(parts)
    return t[:400] if t else "(no evidence retrieved)"

def _norm_label(l):
    if isinstance(l, int): return LABELS[l] if 0 <= l < 3 else None
    l = str(l).upper().replace("_", " ")
    return {"SUPPORTS": "SUPPORTS", "SUPPORTED": "SUPPORTS", "REFUTES": "REFUTES", "REFUTED": "REFUTES",
            "NOT ENOUGH INFO": "NOT ENOUGH INFO", "NEI": "NOT ENOUGH INFO"}.get(l)

def load_fever(path=None):
    recs = []
    if path:
        rows = [json.loads(l) for l in open(path)]
    else:
        from datasets import load_dataset
        rows = load_dataset("copenlu/fever_gold_evidence", split="validation")  # verify id/fields on your HF mirror
    for r in rows:
        lab = _norm_label(r["label"])
        if lab: recs.append((r["claim"], lab, _ev_text(r.get("evidence"))))
    return recs

def build_fever(n, seed, K=5, path=None):
    rng = random.Random(seed); recs = load_fever(path); rng.shuffle(recs)
    out, seen = [], set()
    for i in range(n):
        batch = []
        while len(batch) < K and recs:
            c = recs.pop()
            if c[0] in seen: continue
            seen.add(c[0]); batch.append(c)
        if len(batch) < K: break
        parts = [f"Claim: {c}\nEvidence: {e}" for c, _, e in batch]
        shared = "For each numbered part, decide using ONLY the evidence given: SUPPORTS, REFUTES, or NOT ENOUGH INFO."
        hint = f'Answer all {K} parts in order. End with exactly one line:\nFINAL ANSWER: ["SUPPORTS","REFUTES","NOT ENOUGH INFO",...] ({K} labels)'
        out.append(Fever(f"high-{i}", shared, parts, [l for _, l, _ in batch], hint))
    return out


# ---------------- builders ----------------
def build_low(n, seed):
    from datasets import load_dataset
    rng = random.Random(seed)
    g = load_dataset("openai/gsm8k", "main", split="test")
    h = load_dataset("hotpotqa/hotpot_qa", "distractor", split="validation")
    gi = rng.sample(range(len(g)), n // 2); hi = rng.sample(range(len(h)), n - n // 2)
    tasks = []
    for i in gi:
        r = g[i]
        tasks.append(GSM8K(f"low-gsm-{i}", f"Solve the problem.\n\nProblem: {r['question']}",
                           gold=r["answer"].split("####")[-1].strip().replace(",", ""),
                           hint="End with exactly one line: FINAL ANSWER: <number only>"))
    for i in hi:
        r = h[i]; sup = set(r["supporting_facts"]["title"]); paras = []
        for t, s in zip(r["context"]["title"], r["context"]["sentences"]):
            if t in sup: paras.append(f"[{t}] " + "".join(s))
        tasks.append(Hotpot(f"low-hp-{r['id']}", "Answer using the passages.\n\n" + "\n".join(paras) + f"\n\nQuestion: {r['question']}",
                            gold=r["answer"], hint="End with exactly one line: FINAL ANSWER: <short answer span>"))
    rng.shuffle(tasks)
    return tasks

def build_med(n, seed):
    from datasets import load_dataset
    ds = load_dataset("openai/openai_humaneval", split="test")
    rng = random.Random(seed); idx = list(range(len(ds))); rng.shuffle(idx); out = []
    for k in idx:
        if len(out) >= n: break
        t = _make_rubric(ds[k], rng, k)
        if t: out.append(t)
    return out

def build_benchmark(tiers, n, seed=0, fever_path=None):
    b = {}
    if "low" in tiers: b["low"] = build_low(n, seed)
    if "med" in tiers: b["med"] = build_med(n, seed)
    if "high" in tiers: b["high"] = build_fever(n, seed, path=fever_path)
    return b
