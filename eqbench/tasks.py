"""Stratified benchmark across the decomposability spectrum.

  D_low  (D=0.0)  GSM8K (exact match) + HotpotQA (token F1, gold paragraphs)   -- sequential
  D_med  (D=0.5)  HumanEval-derived 4-criterion code review; every label is execution- or
                  construction-verified (correctness by running the unit tests)  -- shared artifact
  D_high (D=1.0)  K=5 independent FEVER claims with gold evidence (3-way)        -- parallel

No gold label is produced by an LLM. Benchmarks are built ONCE and frozen to JSONL with a SHA-256
(``eqbench build``); every run loads the frozen file, so the instance set cannot drift between
runs or machines (the D_med builder depends on test execution timing).
"""
from __future__ import annotations

import ast
import collections
import gzip
import hashlib
import json
import os
import random
import re
import string
import subprocess
import sys
import tempfile
from typing import Optional

from .config import TIER_D

FINAL_RE = re.compile(r"FINAL\s+ANSWER\s*[:\-]?\s*", re.I)
PART_RE = re.compile(r"PART\s*(\d+)\s*[:\-=]\s*\"?([A-Za-z ]+)", re.I)


def after_marker(text: str | None) -> Optional[str]:
    if not text:
        return None
    ms = list(FINAL_RE.finditer(text))
    return text[ms[-1].end():].strip() if ms else None


def parse_part_verdicts(text: str | None) -> dict[int, str]:
    """'PART k: <verdict>' lines -> {k-1: verdict_raw}. Later mentions override earlier ones."""
    out = {}
    for m in PART_RE.finditer(text or ""):
        out[int(m.group(1)) - 1] = m.group(2).strip()
    return out


# =============================================================================== base
class Task:
    tier = ""
    kind = ""
    REGISTRY: dict[str, type] = {}

    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        if cls.kind:
            Task.REGISTRY[cls.kind] = cls

    def __init__(self, id, shared, parts=None, gold=None, hint="", meta=None):
        self.id, self.shared, self.parts, self.gold, self.hint = id, shared, parts, gold, hint
        self.meta = meta or {}

    @property
    def D(self) -> float:
        return TIER_D[self.tier]

    def prompt_text(self, part_idx=None) -> str:
        s = self.shared
        if self.parts:
            idx = range(len(self.parts)) if part_idx is None else part_idx
            s += "\n\n" + "\n".join(f"[Part {i + 1}] {self.parts[i]}" for i in idx)
        return s

    def full_prompt(self) -> str:
        return self.prompt_text() + "\n\n" + self.hint

    def part_labels(self) -> list[str]:
        return [f"Part {i + 1}" for i in range(len(self.parts or []))]

    def extract(self, text) -> Optional[str]:
        raise NotImplementedError

    def score(self, ans) -> float:
        raise NotImplementedError

    def assemble_from_parts(self, verdicts: dict[int, str]) -> Optional[str]:
        """Programmatic (zero-token) reducer over worker 'PART k' verdicts; None if incomplete."""
        return None

    def vote(self, answers):
        """Plurality vote; ties broken by first occurrence (deterministic given sample order)."""
        return collections.Counter(answers).most_common(1)[0][0]

    def to_dict(self) -> dict:
        return {"id": self.id, "kind": self.kind, "tier": self.tier, "shared": self.shared, "parts": self.parts,
                "gold": self.gold, "hint": self.hint, "meta": self.meta}

    @staticmethod
    def from_dict(d: dict) -> "Task":
        cls = Task.REGISTRY[d["kind"]]
        return cls(d["id"], d["shared"], d.get("parts"), d.get("gold"), d.get("hint", ""), d.get("meta"))


# =============================================================================== D_low
NUM_RE = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


class GSM8K(Task):
    tier, kind = "low", "gsm8k"

    def extract(self, text):
        a = after_marker(text)
        if a is None and text:
            bx = re.findall(r"\\boxed\{([^{}]+)\}", text)
            a = bx[-1] if bx else (text.strip() if "\n" not in text.strip() else None)
        if a is None:
            return None
        line = a.split("\n")[0].replace("\u2212", "-").replace("$", "")
        m = NUM_RE.search(line)
        if not m:
            return None
        try:
            return repr(float(m.group().replace(",", "")))
        except ValueError:
            return None

    def score(self, ans):
        if ans is None:
            return 0.0
        return float(abs(float(ans) - float(self.gold)) < 1e-4)


def _norm(s: str) -> str:
    s = s.lower()
    s = "".join(ch for ch in s if ch not in set(string.punctuation))
    s = re.sub(r"\b(a|an|the)\b", " ", s)
    return " ".join(s.split())


class Hotpot(Task):
    tier, kind = "low", "hotpot"

    def extract(self, text):
        a = after_marker(text)
        if a is None and text and "\n" not in text.strip() and len(text.strip()) < 120:
            a = text.strip()
        if not a:
            return None
        a = a.split("\n")[0].strip().strip('"').strip("'").rstrip(".").strip()
        return a or None

    def score(self, ans):
        """Official HotpotQA answer F1 (incl. yes/no/noanswer rule)."""
        if not ans:
            return 0.0
        p, g = _norm(ans), _norm(self.gold)
        if (p in ("yes", "no", "noanswer") or g in ("yes", "no", "noanswer")) and p != g:
            return 0.0
        pt, gt = p.split(), g.split()
        common = collections.Counter(pt) & collections.Counter(gt)
        ns = sum(common.values())
        if ns == 0:
            return 0.0
        pr, rc = ns / len(pt), ns / len(gt)
        return 2 * pr * rc / (pr + rc)


# =============================================================================== D_med
DIMS = ["correctness", "security", "efficiency", "documentation"]
DIM_DEF = {
    "correctness": "Does the code correctly implement the specification for all valid inputs?",
    "security": "Is the code free of injection / unsafe-execution risks (shell calls, eval/exec, unsafe deserialization)?",
    "efficiency": "Is the code free of wasteful or redundant computation?",
    "documentation": "Does the code itself contain a docstring explaining what the function does?",
}
_VERDICT = re.compile(r"\b(PASS|FAIL)\b", re.I)


def _pf(raw: str | None) -> Optional[str]:
    m = _VERDICT.search(raw or "")
    return m.group(1).upper() if m else None


class Rubric(Task):
    tier, kind = "med", "rubric"

    def part_labels(self):
        return [f"Part {i + 1} = {d}" for i, d in enumerate(DIMS)]

    def extract(self, text):
        a = after_marker(text)
        if a is None and text:
            blocks = re.findall(r"\{[^{}]*correctness[^{}]*\}", text, re.I | re.S)
            a = blocks[-1] if blocks else None
        if not a:
            return None
        out = {}
        jm = re.search(r"\{.*?\}", a, re.S)
        if jm:
            try:
                obj = {str(k).lower().strip(): str(v) for k, v in json.loads(jm.group(0)).items()}
                for d in DIMS:
                    v = _pf(obj.get(d))
                    if v:
                        out[d] = v
            except Exception:
                pass
        for d in DIMS:
            if d not in out:
                m = re.search(rf'"?{d}"?\s*[:=]\s*"?\s*(PASS|FAIL)', a, re.I)
                if m:
                    out[d] = m.group(1).upper()
        return json.dumps({d: out[d] for d in DIMS}) if all(d in out for d in DIMS) else None

    def score(self, ans):
        if ans is None:
            return 0.0
        p = json.loads(ans)
        return sum(p[d] == self.gold[d] for d in DIMS) / len(DIMS)

    def assemble_from_parts(self, verdicts):
        vals = {DIMS[i]: _pf(v) for i, v in verdicts.items() if 0 <= i < len(DIMS)}
        return json.dumps({d: vals[d] for d in DIMS}) if all(vals.get(d) for d in DIMS) else None

    def vote(self, answers):
        ps = [json.loads(a) for a in answers]
        return json.dumps({d: collections.Counter(p[d] for p in ps).most_common(1)[0][0] for d in DIMS})


# Shell/process calls are neutralised during label verification: the injected security defect
# (os.system) must be *visible* in the code but must never run on the build machine.
_SAFE_PRELUDE = (
    "import os as _eq_os, subprocess as _eq_sp\n"
    "_eq_os.system = lambda *a, **k: 0\n"
    "_eq_os.popen = lambda *a, **k: None\n"
    "_eq_sp.run = _eq_sp.call = _eq_sp.Popen = _eq_sp.check_output = (lambda *a, **k: None)\n"
)


def run_tests(src: str, test: str, entry: str, timeout: float = 30.0) -> bool:
    prog = f"{_SAFE_PRELUDE}\n{src}\n\n{test}\n\ncheck({entry})\n"
    with tempfile.TemporaryDirectory() as d:
        try:
            r = subprocess.run([sys.executable, "-I", "-c", prog], capture_output=True, timeout=timeout, cwd=d,
                               env={"PATH": os.environ.get("PATH", ""), "PYTHONHASHSEED": "0"})
            return r.returncode == 0
        except subprocess.TimeoutExpired:
            return False


_BIN = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Add}
_CMP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}


class _Mut(ast.NodeTransformer):
    """Single-site mutation operator (arith swap, comparison boundary, int constant +1)."""

    def __init__(self, target):
        self.target, self.i = target, -1

    def _hit(self):
        self.i += 1
        return self.i == self.target

    def visit_BinOp(self, n):
        self.generic_visit(n)
        if type(n.op) in _BIN and self._hit():
            n.op = _BIN[type(n.op)]()
        return n

    def visit_Compare(self, n):
        self.generic_visit(n)
        if n.ops and type(n.ops[0]) in _CMP and self._hit():
            n.ops[0] = _CMP[type(n.ops[0])]()
        return n

    def visit_Constant(self, n):
        if isinstance(n.value, int) and not isinstance(n.value, bool) and self._hit():
            return ast.copy_location(ast.Constant(n.value + 1), n)
        return n


def _is_doc(stmt):
    return (isinstance(stmt, ast.Expr) and isinstance(getattr(stmt, "value", None), ast.Constant)
            and isinstance(stmt.value.value, str))


def _variant(src, entry, mut=None, sec=False, eff=False, doc=False):
    tree = ast.parse(src)
    if mut is not None:
        _Mut(mut).visit(tree)
    fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == entry)
    arg0 = fn.args.args[0].arg
    ins = []
    if sec:
        ins += ast.parse(f"os.system('echo ' + str({arg0}))").body
    if eff:
        ins += ast.parse("_waste = sum(_i * _i for _i in range(200000))").body
    pos = 1 if fn.body and _is_doc(fn.body[0]) else 0
    fn.body[pos:pos] = ins
    if sec:
        tree.body.insert(0, ast.Import(names=[ast.alias(name="os")]))
    if doc:
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Module)) and n.body and _is_doc(n.body[0]):
                n.body.pop(0)
                if not n.body:
                    n.body.append(ast.Pass())
    ast.fix_missing_locations(tree)
    return ast.unparse(tree)


RUBRIC_HINT = ('Judge each criterion PASS or FAIL. End with exactly one line:\n'
               'FINAL ANSWER: {"correctness":"PASS|FAIL","security":"PASS|FAIL","efficiency":"PASS|FAIL",'
               '"documentation":"PASS|FAIL"}')


def make_rubric(row: dict, rng: random.Random) -> Optional[Rubric]:
    src0, entry = row["prompt"] + row["canonical_solution"], row["entry_point"]
    try:
        tree = ast.parse(src0)
        fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == entry)
        spec = ast.get_docstring(fn)
        if not spec or not fn.args.args:
            return None
        base = _variant(src0, entry)
    except Exception:
        return None
    if not run_tests(base, row["test"], entry):
        return None
    d = {k: rng.random() < 0.5 for k in DIMS}  # True = defect injected (balanced labels)
    mut = None
    if d["correctness"]:
        m = _Mut(-1)
        m.visit(ast.parse(src0))
        sites = list(range(m.i + 1))
        rng.shuffle(sites)
        for s in sites[:15]:
            try:
                if not run_tests(_variant(src0, entry, mut=s), row["test"], entry):
                    mut = s
                    break
            except Exception:
                continue
        if mut is None:
            return None
    src = _variant(src0, entry, mut=mut, sec=d["security"], eff=d["efficiency"], doc=d["documentation"])
    ok = run_tests(src, row["test"], entry)
    if ok == d["correctness"]:  # the correctness label must agree with execution
        return None
    gold = {"correctness": "PASS" if ok else "FAIL",
            "security": "FAIL" if d["security"] else "PASS",
            "efficiency": "FAIL" if d["efficiency"] else "PASS",
            "documentation": "FAIL" if d["documentation"] else "PASS"}
    shared = f"Specification (what the function should do):\n{spec}\n\nCode under review:\n```python\n{src}\n```"
    return Rubric(f"med-{row['task_id'].replace('/', '_')}", shared, [f"{k}: {DIM_DEF[k]}" for k in DIMS], gold,
                  RUBRIC_HINT, meta={"dataset": "humaneval", "source_id": row["task_id"], "mutation_site": mut,
                                     "defects": d})


# =============================================================================== D_high
LABELS = ["SUPPORTS", "REFUTES", "NOT ENOUGH INFO"]
_LAB_RE = re.compile(r"NOT\s+ENOUGH\s+INFO(?:RMATION)?|\bNEI\b|SUPPORT(?:S|ED)?\b|REFUTE(?:S|D)?\b", re.I)


def _canon_label(raw: str) -> Optional[str]:
    u = re.sub(r"\s+", " ", raw.upper())
    if u.startswith("NOT ENOUGH") or u == "NEI":
        return "NOT ENOUGH INFO"
    if u.startswith("SUPPORT"):
        return "SUPPORTS"
    if u.startswith("REFUTE"):
        return "REFUTES"
    return None


class Fever(Task):
    tier, kind = "high", "fever"

    def part_labels(self):
        return [f"Part {i + 1} = claim {i + 1}" for i in range(len(self.parts))]

    def _labels(self, s):
        return [_canon_label(m.group(0)) for m in _LAB_RE.finditer(s or "")]

    def extract(self, text):
        K = len(self.gold)
        a = after_marker(text)
        if a is None and text:
            arrs = re.findall(r"\[[^\[\]]*\]", text, re.S)
            arrs = [x for x in arrs if len(self._labels(x)) >= K]
            if arrs:
                a = arrs[-1]
            else:
                v = parse_part_verdicts(text)
                a = self.assemble_from_parts(v)
                return a
        if not a:
            return None
        labs = [x for x in self._labels(a) if x]
        return json.dumps(labs[:K]) if len(labs) >= K else None

    def score(self, ans):
        if ans is None:
            return 0.0
        p = json.loads(ans)
        return sum(a == b for a, b in zip(p, self.gold)) / len(self.gold)

    def assemble_from_parts(self, verdicts):
        K = len(self.gold)
        labs = [_canon_label(verdicts[i]) if i in verdicts else None for i in range(K)]
        return json.dumps(labs) if all(labs) else None

    def vote(self, answers):
        ps = [json.loads(a) for a in answers]
        return json.dumps([collections.Counter(p[i] for p in ps).most_common(1)[0][0] for i in range(len(self.gold))])


def _ev_text(ev, max_chars: int = 400) -> str:
    """Flatten FEVER evidence (HF copenlu format [[title, line, sentence], ...] or strings)."""
    if not ev:
        return "(no evidence retrieved)"
    parts = []

    def walk(x):
        if isinstance(x, str):
            if x.strip():
                parts.append(x.strip())
        elif isinstance(x, (list, tuple)):
            if len(x) >= 3 and isinstance(x[0], str) and isinstance(x[-1], str) and not isinstance(x[1], (list, dict)):
                title = x[0].replace("_", " ").replace("-LRB-", "(").replace("-RRB-", ")")
                parts.append(f"{title}: {x[-1].strip()}")
            else:
                for y in x:
                    walk(y)
        elif isinstance(x, dict):
            walk(x.get("text") or x.get("sentence") or "")

    walk(ev)
    seen, uniq = set(), []
    for p in parts:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    t = " ".join(uniq).replace("-LRB-", "(").replace("-RRB-", ")")
    if len(t) > max_chars:  # deterministic, tokenizer-independent truncation at a word boundary
        t = t[:max_chars].rsplit(" ", 1)[0] + " ..."
    return t or "(no evidence retrieved)"


def _norm_label(l) -> Optional[str]:
    if isinstance(l, int):
        return LABELS[l] if 0 <= l < 3 else None
    return _canon_label(str(l).replace("_", " "))


# =============================================================================== loaders
def _jsonl(path):
    op = gzip.open if str(path).endswith(".gz") else open
    with op(path, "rt", encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def _find(data_dir, *names):
    if not data_dir:
        return None
    for n in names:
        p = os.path.join(data_dir, n)
        if os.path.exists(p):
            return p
    return None


def load_gsm8k(data_dir=None):
    p = _find(data_dir, "gsm8k_test.jsonl", "gsm8k/test.jsonl", "test.jsonl")
    if p:
        return _jsonl(p)
    from datasets import load_dataset

    return [dict(r) for r in load_dataset("openai/gsm8k", "main", split="test")]


def load_hotpot(data_dir=None):
    """Returns rows normalised to {id, question, answer, paras: [(title, text)], support: set(titles)}."""
    p = _find(data_dir, "hotpot_dev_distractor_v1.json", "hotpot_dev.jsonl", "hotpot_dev.json")
    rows = []
    if p:
        raw = _jsonl(p) if p.endswith(".jsonl") else json.load(open(p, encoding="utf-8"))
        for r in raw:
            ctx = r["context"]
            if isinstance(ctx, dict):  # HF layout
                paras = [(t, "".join(s)) for t, s in zip(ctx["title"], ctx["sentences"])]
                sup = set(r["supporting_facts"]["title"])
            else:  # original layout [[title, [sents]], ...]
                paras = [(t, "".join(s)) for t, s in ctx]
                sup = {t for t, _ in r["supporting_facts"]}
            rows.append({"id": r.get("_id") or r.get("id"), "question": r["question"], "answer": r["answer"],
                         "paras": paras, "support": sup})
        return rows
    from datasets import load_dataset

    for r in load_dataset("hotpotqa/hotpot_qa", "distractor", split="validation"):
        paras = [(t, "".join(s)) for t, s in zip(r["context"]["title"], r["context"]["sentences"])]
        rows.append({"id": r["id"], "question": r["question"], "answer": r["answer"], "paras": paras,
                     "support": set(r["supporting_facts"]["title"])})
    return rows


def load_humaneval(data_dir=None):
    p = _find(data_dir, "HumanEval.jsonl.gz", "HumanEval.jsonl", "humaneval.jsonl")
    if p:
        return _jsonl(p)
    from datasets import load_dataset

    return [dict(r) for r in load_dataset("openai/openai_humaneval", split="test")]


def load_fever(data_dir=None, max_evidence_chars=400):
    p = _find(data_dir, "fever_dev.jsonl", "fever_gold_evidence_validation.jsonl", "fever.jsonl")
    if p:
        rows = _jsonl(p)
    else:
        from datasets import load_dataset

        rows = load_dataset("copenlu/fever_gold_evidence", split="validation")
    recs = []
    for r in rows:
        lab = _norm_label(r["label"])
        if lab:
            recs.append({"claim": r["claim"].strip(), "label": lab,
                         "evidence": _ev_text(r.get("evidence"), max_evidence_chars),
                         "source_id": str(r.get("id", r.get("original_id", "")))})
    return recs


# =============================================================================== builders
def build_low(n, seed, data_dir=None, hotpot_distractors=0):
    rng = random.Random(f"low|{seed}")
    g, h = load_gsm8k(data_dir), load_hotpot(data_dir)
    gi = rng.sample(range(len(g)), n // 2)
    hi = rng.sample(range(len(h)), n - n // 2)
    tasks = []
    for i in gi:
        r = g[i]
        tasks.append(GSM8K(f"low-gsm-{i}", f"Solve the problem.\n\nProblem: {r['question']}",
                           gold=r["answer"].split("####")[-1].strip().replace(",", ""),
                           hint="End with exactly one line: FINAL ANSWER: <number only>",
                           meta={"dataset": "gsm8k", "source_id": i}))
    for i in hi:
        r = h[i]
        gold_p = [(t, s) for t, s in r["paras"] if t in r["support"]]
        dis = [(t, s) for t, s in r["paras"] if t not in r["support"]]
        rng.shuffle(dis)
        paras = gold_p + dis[:hotpot_distractors]
        rng.shuffle(paras)
        body = "\n".join(f"[{t}] {s}" for t, s in paras)
        tasks.append(Hotpot(f"low-hp-{r['id']}", f"Answer using the passages.\n\n{body}\n\nQuestion: {r['question']}",
                            gold=r["answer"], hint="End with exactly one line: FINAL ANSWER: <short answer span>",
                            meta={"dataset": "hotpotqa", "source_id": r["id"], "distractors": hotpot_distractors}))
    rng.shuffle(tasks)
    return tasks


def build_med(n, seed, data_dir=None, log=print):
    ds = load_humaneval(data_dir)
    rng = random.Random(f"med|{seed}")
    idx = list(range(len(ds)))
    rng.shuffle(idx)
    out, rejected = [], 0
    for k in idx:
        if len(out) >= n:
            break
        t = make_rubric(ds[k], random.Random(f"med|{seed}|{ds[k]['task_id']}"))
        if t:
            out.append(t)
        else:
            rejected += 1
    if len(out) < n:
        log(f"[warn] D_med: only {len(out)}/{n} valid rubric instances ({rejected} rejected)")
    return out


def build_high(n, seed, data_dir=None, K=5, balance_labels=True, max_evidence_chars=400):
    rng = random.Random(f"high|{seed}")
    recs = load_fever(data_dir, max_evidence_chars)
    seen, uniq = set(), []
    for r in recs:  # one copy per claim string
        if r["claim"] not in seen:
            seen.add(r["claim"])
            uniq.append(r)
    rng.shuffle(uniq)
    need = n * K
    if balance_labels:
        by = collections.defaultdict(list)
        for r in uniq:
            by[r["label"]].append(r)
        per = [need // 3 + (1 if i < need % 3 else 0) for i in range(3)]
        order = list(LABELS)
        rng.shuffle(order)
        pool = []
        for lab, k in zip(order, per):
            if len(by[lab]) < k:
                raise ValueError(f"FEVER: not enough '{lab}' claims ({len(by[lab])} < {k})")
            pool += by[lab][:k]
        rng.shuffle(pool)
    else:
        pool = uniq[:need]
    if len(pool) < need:
        raise ValueError(f"FEVER: need {need} claims, have {len(pool)}")
    out = []
    shared = "For each numbered part, decide using ONLY the evidence given: SUPPORTS, REFUTES, or NOT ENOUGH INFO."
    hint = (f'Answer all {K} parts in order. End with exactly one line:\n'
            f'FINAL ANSWER: ["SUPPORTS","REFUTES","NOT ENOUGH INFO",...] ({K} labels)')
    for i in range(n):
        batch = pool[i * K:(i + 1) * K]
        parts = [f"Claim: {c['claim']}\nEvidence: {c['evidence']}" for c in batch]
        out.append(Fever(f"high-{i}", shared, parts, [c["label"] for c in batch], hint,
                         meta={"dataset": "fever", "source_ids": [c["source_id"] for c in batch], "K": K}))
    return out


def build_benchmark(tiers, n, seed=0, data_dir=None, fever_k=5, hotpot_distractors=0, log=print):
    b = {}
    if "low" in tiers:
        b["low"] = build_low(n, seed, data_dir, hotpot_distractors)
    if "med" in tiers:
        b["med"] = build_med(n, seed, data_dir, log=log)
    if "high" in tiers:
        b["high"] = build_high(n, seed, data_dir, K=fever_k)
    return b


# =============================================================================== freeze / load
def save_benchmark(bench: dict, path: str, build_args: dict) -> dict:
    from .tokens import count_tokens, tokenizer_info

    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    lines = [json.dumps(t.to_dict(), sort_keys=True, ensure_ascii=False) for ts in bench.values() for t in ts]
    blob = ("\n".join(lines) + "\n").encode("utf-8")
    with open(path, "wb") as f:
        f.write(blob)
    stats = {}
    for tier, ts in bench.items():
        L = sorted(count_tokens(t.full_prompt()) for t in ts)
        stats[tier] = {"n": len(ts), "D": TIER_D[tier], "kinds": dict(collections.Counter(t.kind for t in ts)),
                       "prompt_tokens_min": L[0] if L else 0, "prompt_tokens_median": L[len(L) // 2] if L else 0,
                       "prompt_tokens_max": L[-1] if L else 0}
    meta = {"sha256": hashlib.sha256(blob).hexdigest(), "n_tasks": len(lines), "build_args": build_args,
            "tiers": stats, "tokenizer": tokenizer_info()}
    with open(path + ".meta.json", "w") as f:
        json.dump(meta, f, indent=2)
    return meta


def load_benchmark(path: str, verify: bool = True) -> tuple[list[Task], dict]:
    with open(path, "rb") as f:
        blob = f.read()
    sha = hashlib.sha256(blob).hexdigest()
    meta = {}
    mp = path + ".meta.json"
    if os.path.exists(mp):
        meta = json.load(open(mp))
        if verify and meta.get("sha256") != sha:
            raise ValueError(f"benchmark {path} does not match its recorded SHA-256 (file was modified)")
    meta["sha256"] = sha
    tasks = [Task.from_dict(json.loads(l)) for l in blob.decode("utf-8").splitlines() if l.strip()]
    ids = [t.id for t in tasks]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate task ids in benchmark")
    return tasks, meta
