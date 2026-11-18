"""Single-agent and multi-agent topologies. Every LLM call goes through agent()/terminal(),
which enforce the isomorphic budget ledger."""
from __future__ import annotations
import json, math, re, threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Optional

try:
    from .core import LLM, Ledger, Cfg, count_tokens, truncate_tokens, cost_usd
except ImportError:
    from core import LLM, Ledger, Cfg, count_tokens, truncate_tokens, cost_usd

MIN_GEN = 24

# ---------------- prompts ----------------
SYS_SOLVER = ("You are an expert problem solver. Reason step by step, concisely and carefully, "
              "then finish with the required final answer line.")
REFLECT = ("Critically re-examine your reasoning above for mistakes. Fix any errors, then end with "
           "the line 'FINAL ANSWER: ...' in the required format.")
HANDOFF_RULE = ("Write your reasoning inside <work>...</work>. Then write a message of at most 100 tokens inside "
                "<handoff>...</handoff> containing everything the receiver needs, including a line "
                "'FINAL ANSWER: ...' with your current answer in the required format.")
SYS_DECOMP = ("You are the DECOMPOSER agent. Do NOT solve the task. Output a numbered plan of at most 5 short steps "
              "for a worker agent to follow.")
SYS_WORKER = "You are the WORKER agent. Follow the plan and solve the task. " + HANDOFF_RULE
SYS_VERIF = ("You are the VERIFIER agent. A colleague sent you a handoff (their full work is unavailable). "
             "Independently verify and fix it, then end with 'FINAL ANSWER: ...' in the required format.")
SYS_SUB = ("You are a WORKER agent assigned specific part(s) of a larger task. Solve ONLY your assigned part(s). "
           "Write your reasoning inside <work>...</work>, then write ONLY your assigned verdict(s) inside "
           "<handoff>...</handoff> formatted clearly as 'PART k: <verdict>' (one line per assigned part).")
SYS_AGG = ("You are the AGGREGATOR agent. Combine the worker handoffs into the final answer. "
           "Resolve conflicts carefully and end with 'FINAL ANSWER: ...' in the required format.")
PERSONAS = ["a meticulous analyst who checks every step",
            "a skeptical critic who hunts for errors",
            "a pragmatic generalist who cross-checks with a different method"]
TERM_SYS = "Output ONLY one line starting with 'FINAL ANSWER: ' in the exact required format. No explanation."


@dataclass
class Out:
    text: str = ""
    work: str = ""
    handoff: Optional[str] = None
    finish: str = ""
    tokens: int = 0
    messages: list = field(default_factory=list)
    empty: bool = False


@dataclass
class Ctx:
    llm: LLM
    ledger: Ledger
    task: object
    cfg: Cfg
    seed: int = 0
    handoffs: list = field(default_factory=list)   # (full upstream text, transmitted handoff)
    _read: bool = False
    _lock: threading.Lock = field(default_factory=threading.Lock)

    def task_segment(self):
        """First read of the task is T_input; every additional copy an agent ingests is coordination."""
        with self._lock:
            kind = "coord" if self._read else "input"; self._read = True
        return (self.task.full_prompt(), kind)


def _parse_handoff(text):
    m = re.search(r"<handoff>(.*?)(?:</handoff>|\Z)", text, re.S | re.I)
    if not m: return text, None
    return re.sub(r"</?work>", "", text[:m.start()], flags=re.I).strip(), m.group(1).strip()


def agent(ctx, system, sys_kind, segments, cap, out_mode, *, n=1, max_out=None,
          temperature=None, json_mode=False, history=None):
    """One budgeted agent turn. cap = max tokens (ingest+generate) this call may spend.
    out_mode: 'coord' (whole output is a message to others) | 'split' (<work> reasoning, <handoff> coord) | 'final'."""
    L = ctx.ledger
    room = min(cap, L.remaining())
    sys_n = 0 if history else count_tokens(system)
    used, kept = sys_n, []
    for text, kind in segments:
        avail = room - used - MIN_GEN
        if avail <= 0: break
        tn = count_tokens(text)
        if tn > avail: text = truncate_tokens(text, avail); tn = count_tokens(text)
        kept.append((text, kind, tn)); used += tn
    gen_total = room - used
    if not kept or gen_total < MIN_GEN * n:
        return [Out(empty=True) for _ in range(n)]
    per = gen_total // n
    if max_out: per = min(per, max_out)
    if sys_n: L.charge(sys_kind, sys_n)
    for _, kind, tn in kept: L.charge(kind, tn)
    msgs = list(history) if history else [{"role": "system", "content": system}]
    msgs.append({"role": "user", "content": "\n\n".join(t for t, _, _ in kept)})
    reps, pt, ct, lat = ctx.llm.chat(msgs, per, temperature, n, json_mode, ctx.seed)
    L.record_api(pt, ct, lat)
    outs = []
    for rp in reps:
        o = Out(text=rp.text, finish=rp.finish, tokens=rp.tokens,
                messages=msgs + [{"role": "assistant", "content": rp.text}])
        if out_mode == "coord":
            L.charge("coord", rp.tokens); o.handoff = rp.text
        elif out_mode == "split":
            work, ho = _parse_handoff(rp.text); o.work = work
            if ho is not None:
                h = min(count_tokens(ho), rp.tokens)
                L.charge("coord", h); L.charge("reasoning", rp.tokens - h); o.handoff = ho
                with ctx._lock: ctx.handoffs.append((work or rp.text, ho))
            else:
                ho_fallback = rp.text[-600:]
                h = min(count_tokens(ho_fallback), rp.tokens)
                L.charge("coord", h); L.charge("reasoning", rp.tokens - h); o.handoff = ho_fallback
                if len(rp.text) > len(ho_fallback):
                    with ctx._lock: ctx.handoffs.append((rp.text, ho_fallback))
        else:
            L.charge("reasoning", rp.tokens); o.work = rp.text
        outs.append(o)
    return outs


def terminal(ctx, partial, cap=None):
    """Forced answer emission from the reserved B_terminal (same agent continuing its own context -> no ingest charge)."""
    L = ctx.ledger
    room = L.B_terminal - L.t["output"]
    cap = min(cap, room) if cap else room
    if cap < 8: return None
    user = (ctx.task.full_prompt() + "\n\nYour reasoning so far (may be incomplete):\n" +
            truncate_tokens(partial or "", 1500) + "\n\nNow output only the final answer line.")
    reps, pt, ct, lat = ctx.llm.chat([{"role": "system", "content": TERM_SYS}, {"role": "user", "content": user}],
                                     cap, temperature=0.0, seed=ctx.seed)
    L.record_api(pt, ct, lat); L.charge("output", reps[0].tokens)
    return reps[0].text


def finalize(ctx, text):
    a = ctx.task.extract(text)
    if a is None and text:
        t = terminal(ctx, text)
        a = ctx.task.extract(t) if t else None
    return a


def _ans(ctx, o):
    return ctx.task.extract(o.handoff or "") or ctx.task.extract(o.text or "")


# ---------------- single-agent topologies ----------------
def single_cot(ctx):
    L = ctx.ledger
    o = agent(ctx, SYS_SOLVER, "input", [ctx.task_segment()], L.remaining(), "final")[0]
    return (None if o.empty else finalize(ctx, o.text)), {}


def single_reflect(ctx):
    """One agent, extended self-reflection loop in its own context (no coordination tokens)."""
    L, t = ctx.ledger, ctx.task
    o = agent(ctx, SYS_SOLVER, "input", [ctx.task_segment()], L.remaining(), "final",
              max_out=max(MIN_GEN, int(L.remaining() * 0.5)))[0]
    if o.empty: return None, {}
    answers, hist, last, rounds = [t.extract(o.text)], o.messages, o.text, 0
    for _ in range(ctx.cfg.reflect_rounds):
        if L.remaining() < 100: break
        r = agent(ctx, "", "input", [(REFLECT, "input")], L.remaining(), "final", history=hist,
                  max_out=max(MIN_GEN, int(L.remaining() * 0.6)))[0]
        if r.empty: break
        hist, last, rounds = r.messages, r.text, rounds + 1
        answers.append(t.extract(r.text))
        if answers[-1] is not None and answers[-1] == answers[-2]: break
    good = [a for a in answers if a is not None]
    return (good[-1] if good else finalize(ctx, last)), {"rounds": rounds}


def single_bon(ctx):
    """Self-consistency: N samples from one prompt (n=N, prompt billed once), majority vote."""
    L, t, cfg = ctx.ledger, ctx.task, ctx.cfg
    seg = ctx.task_segment()
    avail = L.remaining() - count_tokens(SYS_SOLVER) - count_tokens(seg[0])
    N = max(1, min(cfg.bon_max_n, avail // cfg.bon_sample_tokens))
    outs = agent(ctx, SYS_SOLVER, "input", [seg], L.remaining(), "final", n=N, temperature=cfg.temp_diverse)
    answers = []
    for o in outs:
        if o.empty: continue
        a = t.extract(o.text)
        if a is None:
            tt = terminal(ctx, o.text, cap=max(8, L.B_terminal // N)); a = t.extract(tt) if tt else None
        if a is not None: answers.append(a)
    return (t.vote(answers) if answers else None), {"n": N}


# ---------------- multi-agent topologies ----------------
def mas_seq(ctx):
    """Decomposer -> Worker -> Verifier. Downstream agents see ONLY the transmitted message (DPI bottleneck)."""
    L = ctx.ledger; avail = L.remaining()
    decomp_cap = max(int(avail * 0.25), min(avail // 2, count_tokens(SYS_DECOMP) + count_tokens(ctx.task.full_prompt()) + 160))
    d = agent(ctx, SYS_DECOMP, "coord", [ctx.task_segment()], decomp_cap, "coord", max_out=160)[0]
    verif_reserve = min(int(avail * 0.25), count_tokens(ctx.task.full_prompt()) + 300)
    w = agent(ctx, SYS_WORKER, "coord", [ctx.task_segment(), ("PLAN:\n" + (d.handoff or ""), "coord")],
              max(0, L.remaining() - verif_reserve), "split")[0]
    v = agent(ctx, SYS_VERIF, "coord", [ctx.task_segment(), ("COLLEAGUE HANDOFF:\n" + (w.handoff or ""), "coord")],
              L.remaining(), "final")[0]
    final = _ans(ctx, v) if not v.empty else None
    if final is None: final = finalize(ctx, v.text or w.text)
    return final, {}


def _parse_assign(text, task, W):
    try:
        ws = json.loads(text)["workers"]
        asg = [{"parts": [int(p) - 1 for p in w.get("parts", [])], "focus": str(w.get("focus", ""))[:200]} for w in ws][:W]
    except Exception:
        return None
    if not task.parts: return asg or None
    npart, seen, clean = len(task.parts), set(), []
    for a in asg:
        ps = [p for p in a["parts"] if 0 <= p < npart and p not in seen]; seen.update(ps)
        if ps: clean.append({"parts": ps, "focus": a["focus"]})
    missing = [p for p in range(npart) if p not in seen]
    if missing:
        if clean: clean[-1]["parts"] += missing
        else: clean = [{"parts": missing, "focus": ""}]
    return clean


def mas_hier(ctx):
    """Coordinator -> M parallel sub-agents -> Aggregator."""
    L, t, cfg = ctx.ledger, ctx.task, ctx.cfg; avail = L.remaining(); W = cfg.max_workers
    if t.parts:
        instr = (f"The task has {len(t.parts)} numbered parts. Distribute them across up to {W} parallel workers "
                 "(prefer 1 independent part per worker when parts are independent). "
                 'Reply strictly as JSON: {"workers":[{"parts":[1],"focus":"short instruction"},{"parts":[2],"focus":"short instruction"}]}')
    else:
        instr = (f"Split the task into at most {W} ordered subgoals, one per worker. "
                 'Reply strictly as JSON: {"workers":[{"parts":[],"focus":"short subgoal 1"},{"parts":[],"focus":"short subgoal 2"}]}')
    coord_cap = max(int(avail * 0.25), min(avail // 2, count_tokens(t.full_prompt()) + 240))
    c = agent(ctx, "You are the COORDINATOR agent. Do not solve the task. " + instr, "coord", [ctx.task_segment()],
              coord_cap, "coord", max_out=200, json_mode=True)[0]
    asg = _parse_assign(c.handoff or "", t, W); fallback = asg is None
    if fallback:
        if t.parts:
            k = min(W, len(t.parts)); asg = [{"parts": list(range(i, len(t.parts), k)), "focus": ""} for i in range(k)]
        else:
            asg = [{"parts": [], "focus": "Solve the whole task."}]
    agg_reserve = min(int(avail * 0.20), 600)
    per = max(0, (L.remaining() - agg_reserve) // len(asg))

    def run(a):
        body = t.prompt_text(a["parts"] if t.parts else None)
        if t.parts and len(a["parts"]) < len(t.parts):
            p_hint = f"Your assignment: Part(s) {[p + 1 for p in a['parts']]} ONLY. {a['focus']}\nGive your verdict for each assigned part in <handoff> as 'PART k: <verdict>'."
        else:
            p_hint = ((f"Your assignment: parts {[p + 1 for p in a['parts']]}. " if t.parts else "") + a["focus"] + "\n" + t.hint).strip()
        return agent(ctx, SYS_SUB, "coord", [(body, "coord"), (p_hint, "coord")], per, "split")[0]
    with ThreadPoolExecutor(len(asg)) as ex: outs = list(ex.map(run, asg))

    hand = "\n".join(f"[Worker {i+1}] {o.handoff}" for i, o in enumerate(outs) if not o.empty)
    segs = [(f"There are {len(t.parts) if t.parts else 'N/A'} parts. {t.hint}", "coord")]
    if not t.parts: segs.append((t.prompt_text(), "coord"))
    segs.append((hand, "coord"))
    g = agent(ctx, SYS_AGG, "coord", segs, L.remaining(), "final")[0]
    final = _ans(ctx, g) if not g.empty else None
    if final is None: final = finalize(ctx, g.text or hand)
    return final, {"workers": len(asg), "assign_fallback": fallback}


def mas_debate(ctx):
    """A agents, R rounds of structured debate; peers' handoffs are the only cross-agent channel; majority vote."""
    L, t, cfg = ctx.ledger, ctx.task, ctx.cfg; A, R = cfg.debate_agents, cfg.debate_rounds
    hist = [None] * A; outs = [None] * A
    for r in range(R):
        cap = L.remaining() // (A * (R - r))
        if r == 0:
            segs = [[ctx.task_segment()] for _ in range(A)]    # read order fixed before threads start
            def run(i):
                return agent(ctx, f"You are {PERSONAS[i % 3]} in a team of {A} agents debating a task. " + HANDOFF_RULE,
                             "coord", segs[i], cap, "split", max_out=450, temperature=cfg.temp_diverse)[0]
        else:
            prev = [o.handoff if o and not o.empty else "" for o in outs]
            def run(i):
                peers = "\n".join(f"[Agent {j+1}] {prev[j]}" for j in range(A) if j != i)
                msg = ("Other agents' positions:\n" + peers +
                       "\n\nConsider them, re-check your own reasoning, and update. " + HANDOFF_RULE)
                return agent(ctx, "", "coord", [(msg, "coord")], cap, "split", history=hist[i],
                             max_out=450, temperature=cfg.temp_diverse)[0]
        with ThreadPoolExecutor(A) as ex: new = list(ex.map(run, range(A)))
        for i, o in enumerate(new):
            if not o.empty: outs[i] = o; hist[i] = o.messages
    answers = [a for a in (_ans(ctx, o) for o in outs if o and not o.empty) if a is not None]
    if answers: return t.vote(answers), {"agents": A, "rounds": R}
    best = max((o.text for o in outs if o and not o.empty), key=len, default="")
    return (finalize(ctx, best) if best else None), {"agents": A, "rounds": R}


TOPOLOGIES = {"single_cot": (single_cot, "single"), "single_reflect": (single_reflect, "single"),
              "single_bon": (single_bon, "single"), "mas_seq": (mas_seq, "multi"),
              "mas_hier": (mas_hier, "multi"), "mas_debate": (mas_debate, "multi")}


def _cos(a, b):
    na = math.sqrt(sum(x * x for x in a)); nb = math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0


def run_instance(llm, task, topo, B, trial, cfg, seed):
    fn, kind = TOPOLOGIES[topo]
    ctx = Ctx(llm=llm, ledger=Ledger(B), task=task, cfg=cfg, seed=seed)
    err, final, extra = None, None, {}
    try:
        final, extra = fn(ctx)
    except Exception as e:  # keep the run alive; analysis drops errored rows
        err = f"{type(e).__name__}: {e}"
    L = ctx.ledger
    drift = None
    if cfg.drift and ctx.handoffs and err is None:
        try:
            texts = [x for pair in ctx.handoffs for x in pair]
            E = llm.embed(texts, cfg.embed_model)
            ds = [1 - _cos(E[2 * i], E[2 * i + 1]) for i in range(len(ctx.handoffs))]
            drift = sum(ds) / len(ds)
        except Exception:
            drift = None
    return {"task_id": task.id, "tier": task.tier, "kind": task.kind, "model": llm.model, "topology": topo, "arch": kind,
            "budget": B, "trial": trial, "final": final, "score": task.score(final) if err is None else None,
            "t_input": L.t["input"], "t_reasoning": L.t["reasoning"], "t_coord": L.t["coord"],
            "t_output": L.t["output"], "total": L.total(), "cor": L.cor(),
            "api_prompt": L.api_prompt, "api_completion": L.api_completion, "calls": L.calls,
            "latency_s": L.latency, "cost_usd": cost_usd(llm.model, L.api_prompt, L.api_completion),
            "drift": drift, "extra": extra, "error": err}
