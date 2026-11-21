"""Single-agent and multi-agent topologies under an isomorphic token budget.

Every LLM call goes through ``agent()`` (deliberation pool) or ``terminal()`` (reserved answer pool).
``agent()`` reserves budget atomically, fits/truncates the ingested segments, caps generation, counts
the *returned* text with the canonical tokenizer, hard-truncates anything beyond the cap, and commits
the exact charges. Downstream code only ever sees the (possibly truncated) text that was paid for.

Topologies (all share the same model, temperature policy and ledger rules):
  single_cot      one agent, one long chain of thought
  single_reflect  one agent, self-reflection rounds in its own context (KV-cache, no coord tokens)
  single_bon      self-consistency: N samples of one prompt (prompt ingested once), plurality vote
  mas_seq         Decomposer -> Worker -> Verifier; downstream sees ONLY the handoff (DPI bottleneck)
  mas_hier        Coordinator -> up to M parallel workers -> Aggregator
  mas_debate      A agents x R rounds; peers' handoffs are the only cross-agent channel; plurality vote
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Optional

from .config import Cfg
from .ledger import Ledger
from .llm import BaseLLM, cost_usd
from .tasks import FINAL_RE, Task, parse_part_verdicts
from .tokens import count_tokens, tail_tokens, truncate_tokens

# ------------------------------------------------------------------ prompts
SYS_SOLVER = ("You are an expert problem solver. Reason step by step, concisely and carefully, "
              "then finish with the required final answer line.")
REFLECT = ("Critically re-examine your reasoning above for mistakes. Fix any errors, then end with "
           "the line 'FINAL ANSWER: ...' in the required format.")


def handoff_rule(k: int) -> str:
    return (f"Write your reasoning inside <work>...</work>. Then write a message of at most {k} tokens inside "
            "<handoff>...</handoff> containing everything the receiver needs, including a line "
            "'FINAL ANSWER: ...' with your current answer in the required format.")


SYS_DECOMP = ("You are the DECOMPOSER agent. Do NOT solve the task. Output a numbered plan of at most 5 short "
              "steps for a worker agent to follow.")
SYS_VERIF = ("You are the VERIFIER agent. A colleague sent you a handoff (their full work is unavailable). "
             "Independently verify and fix it, then end with 'FINAL ANSWER: ...' in the required format.")
SYS_SUB = ("You are a WORKER agent assigned specific part(s) of a larger task. Solve ONLY your assigned part(s). "
           "Write your reasoning inside <work>...</work>, then write ONLY your assigned verdict(s) inside "
           "<handoff>...</handoff> formatted clearly as 'PART k: <verdict>' (one line per assigned part).")
SYS_SUB_WHOLE = "You are a WORKER agent in a team. Solve the subgoal you are given for the task. "
SYS_AGG = ("You are the AGGREGATOR agent. Combine the worker handoffs into the final answer. "
           "Resolve conflicts carefully and end with 'FINAL ANSWER: ...' in the required format.")
PERSONAS = ["a meticulous analyst who checks every step",
            "a skeptical critic who hunts for errors",
            "a pragmatic generalist who cross-checks with a different method"]
TERM_SYS = "Output ONLY one line starting with 'FINAL ANSWER: ' in the exact required format. No explanation."

PROMPTS = {"SYS_SOLVER": SYS_SOLVER, "REFLECT": REFLECT, "SYS_DECOMP": SYS_DECOMP, "SYS_VERIF": SYS_VERIF,
           "SYS_SUB": SYS_SUB, "SYS_SUB_WHOLE": SYS_SUB_WHOLE, "SYS_AGG": SYS_AGG, "PERSONAS": PERSONAS,
           "TERM_SYS": TERM_SYS, "HANDOFF_RULE": handoff_rule(100)}


def prompts_hash() -> str:
    return hashlib.sha256(json.dumps(PROMPTS, sort_keys=True).encode()).hexdigest()[:12]


# ------------------------------------------------------------------ state
@dataclass
class Out:
    text: str = ""
    work: str = ""
    handoff: Optional[str] = None
    finish: str = ""
    tokens: int = 0
    messages: list = field(default_factory=list)
    empty: bool = False
    truncated: bool = False


@dataclass
class Ctx:
    llm: BaseLLM
    ledger: Ledger
    task: Task
    cfg: Cfg
    seed: int = 0
    trace: bool = False
    handoffs: list = field(default_factory=list)  # (sender's full text, transmitted handoff) for drift
    starved: int = 0
    prompt_truncated: bool = False
    hard_truncations: int = 0
    _read: bool = False
    _occ: Counter = field(default_factory=Counter)
    _lock: threading.Lock = field(default_factory=threading.Lock)

    def task_segment(self):
        """First read of the task is T_input; every additional copy an agent ingests is coordination."""
        with self._lock:
            kind = "coord" if self._read else "input"
            self._read = True
        return (self.task.full_prompt(), kind, "task")

    def occurrence(self, *parts) -> int:
        k = hashlib.sha256(json.dumps(parts, sort_keys=True, default=str).encode()).hexdigest()
        with self._lock:
            i = self._occ[k]
            self._occ[k] += 1
        return i


def _parse_handoff(text):
    m = re.search(r"<handoff>(.*?)(?:</handoff>|\Z)", text, re.S | re.I)
    if not m:
        return text, None
    return re.sub(r"</?work>", "", text[:m.start()], flags=re.I).strip(), m.group(1).strip()


def _empties(n):
    return [Out(empty=True) for _ in range(n)]


# ------------------------------------------------------------------ the budgeted turn
def agent(ctx: Ctx, role: str, system: str, sys_kind: str, segments, cap: int, out_mode: str, *, n: int = 1,
          max_out: int | None = None, temperature: float | None = None, json_mode: bool = False,
          history: list | None = None) -> list[Out]:
    """One budgeted agent turn.

    cap       max tokens (ingest + generate) this call may spend from the deliberation pool
    segments  [(text, kind[, tag])] ingested in order; kind in {input, coord}; truncated to fit
    out_mode  'coord' (whole output is a message) | 'split' (<work> reasoning / <handoff> coord) |
              'final' (FINAL ANSWER line -> output, rest -> reasoning)
    history   continue the agent's OWN prior context (free); system prompt is then not re-charged
    """
    L, cfg = ctx.ledger, ctx.cfg
    temperature = cfg.temperature if temperature is None else temperature
    granted = L.reserve(cap, "delib")
    committed = False
    try:
        sys_n = 0 if history is not None else count_tokens(system)
        if granted - sys_n < cfg.min_gen * n:
            ctx.starved += 1
            return _empties(n)
        used, kept = sys_n, []
        for seg in segments:
            text, kind = seg[0], seg[1]
            tag = seg[2] if len(seg) > 2 else ""
            avail = granted - used - cfg.min_gen * n
            if avail <= 0:
                if tag == "task":
                    ctx.prompt_truncated = True
                break
            tn = count_tokens(text)
            if tn > avail:
                text = truncate_tokens(text, avail)
                tn = count_tokens(text)
                if tag == "task":
                    ctx.prompt_truncated = True
            if tn == 0:
                continue
            kept.append((text, kind, tn))
            used += tn
        gen_total = granted - used
        if not kept or gen_total < cfg.min_gen * n:
            ctx.starved += 1
            return _empties(n)
        per = gen_total // n
        if max_out:
            per = min(per, int(max_out))
        msgs = list(history) if history is not None else [{"role": "system", "content": system}]
        msgs.append({"role": "user", "content": "\n\n".join(t for t, _, _ in kept)})
        occ = ctx.occurrence(msgs, per, temperature, n, json_mode)
        res = ctx.llm.chat(msgs, per, temperature, n=n, seed=ctx.seed, json_mode=json_mode, occurrence=occ)
        hidden_total = sum(s.hidden_reasoning for s in res.samples)
        L.record_api(res.prompt_tokens, res.completion_tokens, res.latency, hidden_total, res.cached)

        charges: Counter = Counter()
        if sys_n:
            charges[sys_kind] += sys_n
        for _, kind, tn in kept:
            charges[kind] += tn
        outs = []
        for s in res.samples:
            hidden = min(int(s.hidden_reasoning), per)
            allowed = per - hidden
            text = s.text or ""
            vis = count_tokens(text)
            trunc = False
            if vis > allowed:  # hard ceiling: the system only ever sees what it paid for
                text = truncate_tokens(text, allowed)
                vis = count_tokens(text)
                trunc = True
                ctx.hard_truncations += 1
            charges["reasoning"] += hidden
            o = Out(text=text, finish=s.finish, tokens=vis + hidden, truncated=trunc,
                    messages=msgs + [{"role": "assistant", "content": text}])
            if out_mode == "coord":
                charges["coord"] += vis
                o.handoff = text
            elif out_mode == "split":
                work, ho = _parse_handoff(text)
                if ho is None:  # no tag: the receiver gets the sender's last k tokens
                    ho = tail_tokens(text, cfg.handoff_fallback_tokens)
                    work = text
                h = min(count_tokens(ho), vis)
                charges["coord"] += h
                charges["reasoning"] += vis - h
                o.work, o.handoff = work, ho
                if work and work != ho:
                    with ctx._lock:
                        ctx.handoffs.append((work, ho))
            elif out_mode == "final":
                ms = list(FINAL_RE.finditer(text))
                ans_n = min(count_tokens(text[ms[-1].start():]), vis) if ms else 0
                charges["output"] += ans_n
                charges["reasoning"] += vis - ans_n
                o.work = text
            else:
                raise ValueError(out_mode)
            outs.append(o)
        ev = {"role": role, "mode": out_mode, "n": n, "max_tokens": per, "api_prompt": res.prompt_tokens,
              "api_completion": res.completion_tokens, "hidden": hidden_total, "latency": round(res.latency, 4),
              "cached": res.cached, "finish": [s.finish for s in res.samples],
              "truncated": [o.truncated for o in outs]}
        if ctx.trace:
            ev["messages"] = msgs
            ev["outputs"] = [o.text for o in outs]
        L.commit("delib", granted, charges, ev)
        committed = True
        return outs
    finally:
        if not committed:
            L.release("delib", granted)


def terminal(ctx: Ctx, partial: str | None, cap: int | None = None, role: str = "terminal") -> Optional[str]:
    """Forced answer emission from the reserved B_terminal. The agent continues its OWN context
    (KV-cache rule), so re-reading the task + its own partial reasoning is not charged."""
    L, cfg = ctx.ledger, ctx.cfg
    granted = L.reserve(cap if cap else L.B_terminal, "terminal")
    committed = False
    try:
        if granted < 8:
            return None
        user = (ctx.task.full_prompt() + "\n\nYour reasoning so far (may be incomplete):\n"
                + tail_tokens(partial or "", cfg.terminal_context_tokens) + "\n\nNow output only the final answer line.")
        msgs = [{"role": "system", "content": TERM_SYS}, {"role": "user", "content": user}]
        occ = ctx.occurrence(msgs, granted, cfg.temp_terminal)
        res = ctx.llm.chat(msgs, granted, cfg.temp_terminal, n=1, seed=ctx.seed, occurrence=occ)
        s = res.samples[0]
        hidden = min(int(s.hidden_reasoning), granted)
        L.record_api(res.prompt_tokens, res.completion_tokens, res.latency, hidden, res.cached)
        text = s.text or ""
        if count_tokens(text) > granted - hidden:
            text = truncate_tokens(text, granted - hidden)
            ctx.hard_truncations += 1
        ev = {"role": role, "mode": "terminal", "n": 1, "max_tokens": granted, "api_prompt": res.prompt_tokens,
              "api_completion": res.completion_tokens, "hidden": hidden, "latency": round(res.latency, 4),
              "cached": res.cached, "finish": [s.finish]}
        if ctx.trace:
            ev["messages"] = msgs
            ev["outputs"] = [text]
        L.commit("terminal", granted, {"output": count_tokens(text), "reasoning": hidden}, ev)
        committed = True
        return text
    finally:
        if not committed:
            L.release("terminal", granted)


def finalize(ctx: Ctx, text: str | None):
    a = ctx.task.extract(text) if text else None
    if a is None and text:
        t = terminal(ctx, text)
        a = ctx.task.extract(t) if t else None
    return a


def _ans(ctx: Ctx, o: Out):
    return ctx.task.extract(o.handoff or "") or ctx.task.extract(o.text or "")


# ------------------------------------------------------------------ single-agent topologies
def single_cot(ctx: Ctx):
    L = ctx.ledger
    o = agent(ctx, "solver", SYS_SOLVER, "input", [ctx.task_segment()], L.remaining(), "final")[0]
    return (None if o.empty else finalize(ctx, o.text)), {}


def single_reflect(ctx: Ctx):
    """One agent; extended self-reflection loop in its own context (no coordination tokens)."""
    L, t, cfg = ctx.ledger, ctx.task, ctx.cfg
    o = agent(ctx, "solver", SYS_SOLVER, "input", [ctx.task_segment()], L.remaining(), "final",
              max_out=max(cfg.min_gen, int(L.remaining() * cfg.reflect_first_frac)))[0]
    if o.empty:
        return None, {"rounds": 0}
    answers, hist, last, rounds = [t.extract(o.text)], o.messages, o.text, 0
    for _ in range(cfg.reflect_rounds):
        if L.remaining() < 100:
            break
        r = agent(ctx, f"reflect{rounds + 1}", "", "input", [(REFLECT, "input")], L.remaining(), "final",
                  history=hist, max_out=max(cfg.min_gen, int(L.remaining() * cfg.reflect_round_frac)))[0]
        if r.empty:
            break
        hist, last, rounds = r.messages, r.text, rounds + 1
        answers.append(t.extract(r.text))
        if answers[-1] is not None and answers[-1] == answers[-2]:
            break  # converged
    good = [a for a in answers if a is not None]
    return (good[-1] if good else finalize(ctx, last)), {"rounds": rounds}


def single_bon(ctx: Ctx):
    """Self-consistency: N samples from one prompt (prompt ingested once), plurality vote.
    N scales with the budget: N = min(bon_max_n, available // bon_sample_tokens)."""
    L, t, cfg = ctx.ledger, ctx.task, ctx.cfg
    seg = ctx.task_segment()
    avail = L.remaining() - count_tokens(SYS_SOLVER) - count_tokens(seg[0])
    N = max(1, min(cfg.bon_max_n, avail // cfg.bon_sample_tokens))
    outs = agent(ctx, "sampler", SYS_SOLVER, "input", [seg], L.remaining(), "final", n=N,
                 temperature=cfg.temp_diverse)
    answers, need = [], []
    for o in outs:
        if o.empty:
            continue
        a = t.extract(o.text)
        if a is not None:
            answers.append(a)
        else:
            need.append(o)
    for o in need:
        rem = L.remaining("terminal")
        if rem < 24:
            break
        cap = min(rem, max(40, L.B_terminal // len(need)))
        tt = terminal(ctx, o.text, cap=cap)
        a = t.extract(tt) if tt else None
        if a is not None:
            answers.append(a)
    return (t.vote(answers) if answers else None), {"n": N, "n_valid": len(answers)}


# ------------------------------------------------------------------ multi-agent topologies
def mas_seq(ctx: Ctx):
    """Decomposer -> Worker -> Verifier. Downstream agents see ONLY the transmitted message."""
    L, cfg, t = ctx.ledger, ctx.cfg, ctx.task
    avail = L.remaining()
    ptoks = count_tokens(t.full_prompt())
    decomp_cap = max(int(avail * cfg.seq_decomp_frac),
                     min(avail // 2, count_tokens(SYS_DECOMP) + ptoks + cfg.seq_decomp_max_out))
    d = agent(ctx, "decomposer", SYS_DECOMP, "coord", [ctx.task_segment()], decomp_cap, "coord",
              max_out=cfg.seq_decomp_max_out)[0]
    verif_reserve = min(int(avail * cfg.seq_verifier_frac), ptoks + cfg.seq_verifier_extra)
    sys_w = "You are the WORKER agent. Follow the plan and solve the task. " + handoff_rule(cfg.handoff_tokens)
    w = agent(ctx, "worker", sys_w, "coord", [ctx.task_segment(), ("PLAN:\n" + (d.handoff or ""), "coord")],
              max(0, L.remaining() - verif_reserve), "split")[0]
    v = agent(ctx, "verifier", SYS_VERIF, "coord",
              [ctx.task_segment(), ("COLLEAGUE HANDOFF:\n" + (w.handoff or ""), "coord")], L.remaining(), "final")[0]
    final = _ans(ctx, v) if not v.empty else None
    if final is None and v.empty and not w.empty:
        final = _ans(ctx, w)  # verifier starved: the pipeline's last valid output is the worker's
    if final is None:
        final = finalize(ctx, v.text or w.text)
    return final, {}


def _parse_assign(text, task: Task, W: int):
    try:
        m = re.search(r"\{.*\}", text, re.S)
        ws = json.loads(m.group(0) if m else text)["workers"]
        asg = [{"parts": [int(p) - 1 for p in (w.get("parts") or [])], "focus": str(w.get("focus", ""))[:200]}
               for w in ws][:W]
    except Exception:
        return None
    if not task.parts:
        asg = [a for a in asg if a["focus"].strip()]
        return asg or None
    npart, seen, clean = len(task.parts), set(), []
    for a in asg:
        ps = [p for p in a["parts"] if 0 <= p < npart and p not in seen]
        seen.update(ps)
        if ps:
            clean.append({"parts": ps, "focus": a["focus"]})
    missing = [p for p in range(npart) if p not in seen]
    if missing:
        if clean:
            clean[-1]["parts"] += missing
        else:
            clean = [{"parts": missing, "focus": ""}]
    return clean


def mas_hier(ctx: Ctx):
    """Coordinator -> up to M parallel workers -> Aggregator."""
    L, t, cfg = ctx.ledger, ctx.task, ctx.cfg
    avail, W = L.remaining(), cfg.max_workers
    if t.parts:
        instr = (f"The task has {len(t.parts)} numbered parts. Distribute them across up to {W} parallel workers "
                 "(prefer 1 independent part per worker when parts are independent). "
                 'Reply strictly as JSON: {"workers":[{"parts":[1],"focus":"short instruction"},'
                 '{"parts":[2],"focus":"short instruction"}]}')
    else:
        instr = (f"Split the task into at most {W} subgoals, one per worker. "
                 'Reply strictly as JSON: {"workers":[{"parts":[],"focus":"short subgoal 1"},'
                 '{"parts":[],"focus":"short subgoal 2"}]}')
    sys_c = "You are the COORDINATOR agent. Do not solve the task. " + instr
    coord_cap = max(int(avail * cfg.hier_coord_frac),
                    min(avail // 2, count_tokens(sys_c) + count_tokens(t.full_prompt()) + cfg.hier_coord_max_out))
    c = agent(ctx, "coordinator", sys_c, "coord", [ctx.task_segment()], coord_cap, "coord",
              max_out=cfg.hier_coord_max_out, json_mode=True)[0]
    asg = _parse_assign(c.handoff or "", t, W)
    assign_fallback = asg is None
    if assign_fallback:  # deterministic round-robin split (part tasks) or a single whole-task worker
        if t.parts:
            k = min(W, len(t.parts))
            asg = [{"parts": list(range(i, len(t.parts), k)), "focus": ""} for i in range(k)]
        else:
            asg = [{"parts": [], "focus": "Solve the whole task."}]
    agg_reserve = min(int(avail * cfg.hier_agg_reserve_frac), cfg.hier_agg_reserve_max)
    per = max(0, (L.remaining() - agg_reserve) // len(asg))

    def run(a):
        if t.parts:
            body = t.prompt_text(a["parts"])
            if len(a["parts"]) < len(t.parts):
                p_hint = (f"Your assignment: Part(s) {[p + 1 for p in a['parts']]} ONLY. {a['focus']}\n"
                          "Give your verdict for each assigned part in <handoff> as 'PART k: <verdict>'.")
            else:
                p_hint = f"Your assignment: all parts. {a['focus']}\nGive one 'PART k: <verdict>' line per part."
            return agent(ctx, "worker", SYS_SUB, "coord", [(body, "coord"), (p_hint, "coord")], per, "split")[0]
        body = t.full_prompt()
        p_hint = f"Your subgoal: {a['focus']}"
        return agent(ctx, "worker", SYS_SUB_WHOLE + handoff_rule(cfg.handoff_tokens), "coord",
                     [(body, "coord"), (p_hint, "coord")], per, "split")[0]

    with ThreadPoolExecutor(len(asg)) as ex:
        outs = list(ex.map(run, asg))

    live = [(i, o) for i, o in enumerate(outs) if not o.empty]
    hand = "\n".join(f"[Worker {i + 1}] {o.handoff}" for i, o in live)
    if t.parts:
        header = (f"There are {len(t.parts)} parts ({'; '.join(t.part_labels())}). {t.hint}")
        segs = [(header, "coord"), (hand, "coord")]
    else:
        segs = [(t.hint, "coord"), (t.prompt_text(), "coord"), (hand, "coord")]
    g = agent(ctx, "aggregator", SYS_AGG, "coord", segs, L.remaining(), "final")[0] if live else Out(empty=True)
    final = _ans(ctx, g) if not g.empty else None
    agg_fallback = None
    if final is None and live:  # zero-token programmatic reducer over what workers already sent
        if t.parts:
            merged = {}
            for _, o in live:
                merged.update(parse_part_verdicts(o.handoff))
            final = t.assemble_from_parts(merged)
            agg_fallback = "parts" if final is not None else None
        else:
            votes = [a for a in (_ans(ctx, o) for _, o in live) if a is not None]
            if votes:
                final, agg_fallback = t.vote(votes), "vote"
    if final is None:
        final = finalize(ctx, g.text or (live[-1][1].text if live else ""))
        agg_fallback = agg_fallback or ("terminal" if final is not None else None)
    return final, {"workers": len(asg), "live_workers": len(live), "assign_fallback": assign_fallback,
                   "agg_fallback": agg_fallback}


def mas_debate(ctx: Ctx):
    """A agents, R rounds; peers' handoffs are the only cross-agent channel; plurality vote."""
    L, t, cfg = ctx.ledger, ctx.task, ctx.cfg
    A, R = cfg.debate_agents, cfg.debate_rounds
    hist, outs = [None] * A, [None] * A
    rule = handoff_rule(cfg.handoff_tokens)
    max_out = cfg.debate_max_out or None
    for r in range(R):
        cap = L.remaining() // (A * (R - r))  # equal share of what is left, per agent per remaining round
        if r == 0:
            segs = [[ctx.task_segment()] for _ in range(A)]  # read order fixed before threads start

            def run(i):
                return agent(ctx, f"debater{i + 1}.r0",
                             f"You are {PERSONAS[i % len(PERSONAS)]} in a team of {A} agents debating a task. " + rule,
                             "coord", segs[i], cap, "split", max_out=max_out, temperature=cfg.temp_diverse)[0]
        else:
            prev = [o.handoff if o and not o.empty else "" for o in outs]

            def run(i, prev=prev, r=r):
                if hist[i] is None:  # never got a turn: cannot continue a context it does not have
                    return Out(empty=True)
                peers = "\n".join(f"[Agent {j + 1}] {prev[j]}" for j in range(A) if j != i and prev[j])
                msg = ("Other agents' positions:\n" + peers +
                       "\n\nConsider them, re-check your own reasoning, and update. " + rule)
                return agent(ctx, f"debater{i + 1}.r{r}", "", "coord", [(msg, "coord")], cap, "split",
                             history=hist[i], max_out=max_out, temperature=cfg.temp_debate_later)[0]
        with ThreadPoolExecutor(A) as ex:
            new = list(ex.map(run, range(A)))
        for i, o in enumerate(new):
            if not o.empty:
                outs[i], hist[i] = o, o.messages
    answers = [a for a in (_ans(ctx, o) for o in outs if o and not o.empty) if a is not None]
    if answers:
        return t.vote(answers), {"agents": A, "rounds": R, "n_valid": len(answers)}
    best = max((o.text for o in outs if o and not o.empty), key=len, default="")
    return (finalize(ctx, best) if best else None), {"agents": A, "rounds": R, "n_valid": 0}


TOPOLOGIES = {"single_cot": (single_cot, "single"), "single_reflect": (single_reflect, "single"),
              "single_bon": (single_bon, "single"), "mas_seq": (mas_seq, "multi"),
              "mas_hier": (mas_hier, "multi"), "mas_debate": (mas_debate, "multi")}


# ------------------------------------------------------------------ one run
def _cos(a, b):
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0


def run_instance(llm: BaseLLM, task: Task, topo: str, B: int, trial: int, cfg: Cfg, seed: int, *,
                 trace: bool = False, price=None) -> tuple[dict, dict | None]:
    fn, arch = TOPOLOGIES[topo]
    ctx = Ctx(llm=llm, ledger=Ledger(B, cfg.b_terminal), task=task, cfg=cfg, seed=seed, trace=trace)
    err, final, extra = None, None, {}
    t0 = time.perf_counter()
    try:
        final, extra = fn(ctx)
        ctx.ledger.check_invariants()
    except Exception as e:  # keep the grid alive; the runner retries errored rows on resume
        err = f"{type(e).__name__}: {str(e)[:500]}"
    wall = time.perf_counter() - t0
    L = ctx.ledger
    drift = None
    if cfg.drift and ctx.handoffs and err is None:
        try:
            texts = [x for pair in ctx.handoffs for x in pair]
            E = llm.embed(texts)
            ds = [1 - _cos(E[2 * i], E[2 * i + 1]) for i in range(len(ctx.handoffs))]
            drift = sum(ds) / len(ds)
        except Exception:
            drift = None
    tot = L.total()
    row = {
        "task_id": task.id, "tier": task.tier, "D": task.D, "kind": task.kind, "model": llm.model,
        "topology": topo, "arch": arch, "budget": B, "trial": trial, "seed": seed,
        "final": final, "parsed": final is not None, "score": task.score(final) if err is None else None,
        "t_input": L.t["input"], "t_reasoning": L.t["reasoning"], "t_coord": L.t["coord"], "t_output": L.t["output"],
        "total": tot, "utilization": tot / B, "cor": L.cor(), "cor_B": L.t["coord"] / B,
        "api_prompt": L.api_prompt, "api_completion": L.api_completion, "api_hidden_reasoning": L.api_hidden_reasoning,
        "calls": L.calls, "cached_calls": L.cached_calls, "latency_s": round(L.latency, 4), "wall_s": round(wall, 4),
        "cost_usd": cost_usd(llm.model, L.api_prompt, L.api_completion, price),
        "starved": ctx.starved, "prompt_truncated": ctx.prompt_truncated, "hard_truncations": ctx.hard_truncations,
        "n_handoffs": len(ctx.handoffs), "drift": drift, "extra": extra, "error": err,
    }
    tr = None
    if trace:
        tr = {"task_id": task.id, "topology": topo, "budget": B, "trial": trial, "model": llm.model,
              "final": final, "gold": task.gold, "events": L.events,
              "handoffs": [{"source": a, "handoff": b} for a, b in ctx.handoffs]}
    return row, tr
