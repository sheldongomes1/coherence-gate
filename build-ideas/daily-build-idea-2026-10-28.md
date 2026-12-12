# daily-build-idea — 2026-10-28 (05:00 EDT run)

## KB scan
- Read `~/workspace/user/github/sheldon-ai-work.md` (12 public repos + 3 private;
  KB last scanned 2026-10-26).
- Prior pitches Oct 2–27 reviewed; nothing repeated. Most recent anchors:
  Oct 22 scoring-pipeline (Deep Review arbiter), Oct 23 coherence-gate
  (Chrysalis chain of custody), Oct 24 qqq-anomaly-lab (SAT peer-audit +
  Observer certificates), Oct 25 pm-confessional (first-price auction
  retrieval market), Oct 26 qqq-eval-suite (XYEval advice-robustness),
  Oct 27 skill-gate (sampling-fidelity check). coherence-gate rested
  5 days since Oct 23 — and its own code, checked today, is the one
  place in the stack where a harness already exists by name.
- Cloned `sheldongomes1/coherence-gate` (depth 1) to verify anchor facts today.

## Anchor chosen: coherence-gate (term sheet vs booking record, eval-gated)
Repo facts (verified in clone today):
- `src/coherence_gate/eval/harness.py` — the harness itself, by name:
  `build_context()` (stub or live Gemini/Claude extractors, direct or MCP
  booking transport, optional triage agent), `run_eval()` (one pass, scored
  as it fell — "evals report reality"), `rescore()`, plus the
  completed-extraction discipline (TIMEOUT / API_ERROR / REFUSAL is never
  a reading and never reused).
- `src/coherence_gate/feedback/propose.py` — `cg propose` turns
  `feedback/feedback.jsonl` into reviewable proposals under `proposals/`,
  each ending "PROPOSAL ONLY". Drafting is an LLM call, writing is code,
  applying is a human commit followed by `make eval` and `make eval-diff`.
- `proposals/DECISIONS.md` — the one real cycle on record: a 3-day
  autocall tolerance proposal was HELD and reverted in its own commit
  because strict catch fell 17/17 → 16/17 and the planted G02 shift was
  auto-cleared with zero human touch. The proposal file stays on record
  unchanged. This is the acceptance gate any harness change must survive.
- `src/coherence_gate/adk/app.py` + `scripts/deploy_agent_engine.py` +
  `Dockerfile` — ADK packaging and a container boundary already exist;
  `src/coherence_gate/sink/bq.py` — the BigQuery trace sink for variant
  results. No agent anywhere in the repo proposes edits to the harness
  itself: the harness is hand-maintained, while everything it measures
  is agent-driven.
- Ripe gap confirmed: the repo has a proposal system for judgment
  changes and golden candidates, but no proposer for the harness. The
  thing that decides what counts as evidence has no eval-driven
  improvement loop of its own.

## 7-day release scan (Oct 21–28, via memory + web search today)
- Agent Compute Engine (announced Oct 22, 2026, AGNTCon + MCPCon, San
  Jose): every agent gets its own hardware-isolated microVM; harness
  (the brain, outside) split from sandbox (the hands, inside — code,
  shell, browser, root access, checkpointed/paused between tool calls);
  sandboxes hold no secrets, credentials attach at network egress with
  short-lived identities. Customer preview "in the coming months" —
  below the GA bar as a service, but the harness/sandbox split is
  implementable today with the repo's existing Dockerfile + Cloud Run,
  and Agent Substrate is open-sourced for Kubernetes. Used as the
  isolation pattern, not as a dependency.
- Gemini 4 Argon self-optimizes ADK (reported Oct 24): an unattended
  11-hour Argon run on the 200k-line ADK codebase (800 files, ~17k unit
  tests) delivered two accepted optimisations — filtering session
  history before copying (session-prep overhead −40%) and lazy-loading
  heavy imports (cold import −21%) — and four proposals were rejected
  in developer review for reliability, maintainability, compatibility,
  or unmeasurable benefit. The lesson is the gate, not the autonomy:
  self-improvement ships only through tests + human review.
- Evo2 (Google DeepMind, arXiv 2610.13025, posted Oct 9; coverage Oct 13
  — just outside the 7-day window, unused in any prior pitch): a
  Proposer–Reflector dual-role policy that rewrites the agent harness,
  organised as a tree of harness variants with crossover search
  (strategies discovered on one branch adapted to another), trained on
  harness-edit trajectories (EvoTIDE). Results: 48.3% on SWE-bench
  Verified (reported; other coverage cites 51.0% for the trained
  evolver vs 46.0% untrained — same paper, different ablation cut),
  82.1% on Polyglot, memory-task gains on LoCoMo/LongMemEval-S.
  HarnessDev (arXiv 2609.01437, Sep 1) is the caution: evolved harnesses
  gain unstably and transfer only partially to held-out tasks — which
  is why the acceptance gate, not the proposer, is the product.
- Nothing else new and GA in the window (Gemini 2.5 retirement on
  Vertex AI Oct 20 is a migration deadline, not a build feature;
  XYEval Oct 26 and the stochasticity paper already used).

## Candidates (ranked)
1. CHOSEN — coherence-gate: Evo2-style Proposer–Reflector harness
   evolver, sandboxed per ACE, gated by the existing proposal system.
   Depends on actual repo code: harness.py is the edited surface,
   propose.py's PROPOSAL ONLY pattern is the delivery contract,
   DECISIONS.md is the acceptance record, eval_diff.py + 118 tests are
   the gate, Dockerfile/Cloud Run is the sandbox.
2. portfolio-brief-gate — harness evolver for its judge gate.
   Discarded: rested since Oct 21 and tempting, but its judge prompts
   are the harness, not a runnable harness module — the pattern lands
   weaker, and it has no proposals/DECISIONS.md gate to inherit.
3. redink-ui — ACE-sandboxed analyst agent sessions. Discarded: UI
   surfacing; the sandbox split matters where untrusted code runs, and
   coherence-gate's harness variants are exactly that.
4. qqq-eval-suite / skill-gate / pm-confessional / scoring-pipeline /
   qqq-anomaly-lab — rested: all pitched within the last six days.

## GitHub issue draft (NOT filed — per 2026-10-18 hard rule: no GitHub writes during the 5am run)

- Target repo: `sheldongomes1/coherence-gate`
- Title: `[build] The harness improves itself: a Proposer–Reflector evolver for eval/harness.py, gated by proposals/DECISIONS.md`
- Labels: `muse`, `build`

### Body

**Pitched:** 2026-10-28

**Where:** `sheldongomes1/coherence-gate` — new
`src/coherence_gate/eval/evolve.py` (Proposer + Reflector agents,
harness-variant tree with crossover) + `src/coherence_gate/eval/sandbox.py`
(variant runner: each harness variant runs in its own container from the
repo's existing `Dockerfile`, no booking credentials inside — mirroring
Agent Compute Engine's harness/sandbox split without depending on its
not-yet-available preview), wiring into
`src/coherence_gate/eval/harness.py` (the edited surface:
`build_context` / `run_eval` / `rescore`), `src/coherence_gate/feedback/propose.py`
(the delivery contract: evolver output lands under
`proposals/harness_evolution/` with the same PROPOSAL ONLY footer, one
proposal per variant), `scripts/eval_diff.py` + the 118-test suite (the
acceptance gate), and `proposals/DECISIONS.md` (the decision record —
a HELD variant is reverted in its own commit and its file stays on
record, exactly as the 3-day autocall tolerance was).

**What:** Give the harness its own improvement loop — but keep the
repo's rule that nothing applies itself. Today `eval/harness.py` is
hand-maintained while everything it measures is agent-driven, and the
only improvement loop in the repo (`cg propose`) covers judgment
changes and golden candidates, never the harness. Build the loop Google
DeepMind's Evo2 describes (arXiv 2610.13025, Oct 9): a Proposer agent
drafts a harness edit (e.g. a new stub-mode behaviour, a stricter
completed-extraction rule, a cheaper `build_context` path — the Argon
ADK run's session-history filtering is the template: same idea, applied
to this harness's own session/context copying), a Reflector agent
examines the variant's eval run and writes feedback, and variants are
organised as a tree with crossover — a strategy that wins on one branch
(e.g. a timeout-handling change that holds catch rate) gets adapted to
another branch. Each variant runs sandboxed, in its own container with
no booking credentials, following the Agent Compute Engine split
announced Oct 22: the harness (brain) stays outside, the variant
(sandbox) runs code inside and can be checkpointed, paused, and thrown
away. Acceptance is the existing gate, unchanged: the variant must hold
or improve catch rate and auto-clear correctness on `make eval`, pass
the full test suite, and survive `eval_diff` — then a human applies it
in its own commit and records the decision in DECISIONS.md. The G02
tolerance hold is the precedent the evolver must respect: a variant
that trades strictness for convenience dies, loudly, on record.
Bank the winning harness strategies the Evo2 way (a small pool of
proven variants the Proposer draws on), and score the evolver itself:
variants proposed vs accepted, and whether accepted variants transfer
to held-out golden cases — HarnessDev's warning that evolved-harness
gains transfer only partially is the metric to watch, not a footnote.

**Novel aspect:** Self-evolving harness — an agentic pattern he has
not built with yet. His agents so far decide (triage), judge (evals),
audit (peer-audit, Oct 24), compete (auction, Oct 25), and propose
judgment changes (cg propose). None of them rewrites the infrastructure
that runs the agents. This is the frontier version of his own feedback
loop: the Proposer–Reflector pair is the first agent in his stack whose
product is a better harness, and the ACE-style sandbox split is the
first time his agents' code runs behind an isolation boundary with no
credentials inside. It also teaches the exact lesson of the Argon ADK
run: unattended self-improvement is real (two accepted optimisations,
40% session overhead gone) and it is only shippable because four
proposals were rejected in review. The gate is the feature.

**Why it matters:** It is "Did it finish?" turned on the verifier's
own machinery: if the harness quietly degrades — a looser extraction
rule, a reused timeout reading, a cheaper context build — every verdict
it issues degrades with it, and no downstream judge can catch that.
Reads to a Google hiring manager as: he took DeepMind's harness-evolution
research and Google Cloud's agent-isolation architecture from this
month, and built the self-improving eval harness that still refuses to
apply its own edits — the eval-first discipline, applied one level up.

**Smallest next step:** Don't build the evolver yet — write one
harness variant by hand first. Pick the Argon template: filter the
session/context copy in `build_context` before it is passed to the
extractors, run `make eval` + `make eval-diff` against baseline, and
draft it as a `proposals/harness_evolution/` file with the PROPOSAL
ONLY footer. If that one manual cycle works end to end, the Proposer
has a format to imitate and the gate has a variant to judge.

---
Filing: standing-approved 2026-10-16; files from main chat on Sheldon's tap.
GitHub issue draft saved — it'll be filed on your next tap.
