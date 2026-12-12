# daily-build-idea — 2026-11-10 (05:00 EST run)

## Run notes
- Anchor: **coherence-gate** — rested all November (last used in this channel before Nov 1; recent anchors: Nov 2 qqq-eval-suite, Nov 3 surface-ledger, Nov 4 signal-intelligence-system, Nov 5 + Nov 8 scoring-pipeline, Nov 6 skill-gate, Nov 7 pm-confessional, Nov 9 qqq-anomaly-lab). No repeat.
- Repo verified read-only in a fresh public clone (2026-11-10): `src/coherence_gate/eval/harness.py` (`run_eval`, single pass over 15 golden docs via `make eval`, ~12 min, ~$2.50), `src/coherence_gate/eval/scoring.py` (`EvalResult`, catch rate on planted discrepancies + false-flag rate on clean fields), `scripts/eval_diff.py` (diffs two runs' `summary.json`), `src/coherence_gate/adk/app.py` (SequentialAgent/ParallelAgent workflow agents over the same pipeline functions; ADK kept out of default deps, `uv pip install google-adk`). Grep confirms **zero multi-run logic** anywhere in the repo.
- The flake problem is documented in the repo's own README: in the one real feedback-loop cycle, "the other rows that moved in that diff are extractor deadline events in one run or the other and are labelled as such, not attributed to the tolerance." Single-pass evals cannot tell a real regression from a flaky extraction — the gate's own eval_diff admits it.
- Feature grounding (last ~7 days, web-verified this run): Google ADK Python **2.14.0**, released Nov 7, 2026 — evaluation modules graduate from experimental to stable; new `MultiRunConfig` lets `adk eval --num-runs` run each eval case multiple times concurrently (`--parallelism`), combining pass rates across runs; new `ToolArgsMatcher` compares tool-call arguments with exact, case-insensitive, numeric-tolerance, or LLM-backed semantic checks. Sources: github.com/google/adk-python/releases/tag/v2.14.0, PyPI google-adk 2.14.0.
- Candidates considered and discarded: (a) Workspace Skills packaging for the desk query (Nov 9 rollout) — coherence-gate already ships a Claude skill and the desk query lives in a Cloud Run app, not a Workspace flow; thinner value, and skill-gate owns the skills theme (Nov 6 idea). (b) Persistent agent memory for the feedback loop (Anthropic's Nov 5–7 agent-memory post) — real gap, but the repo's stance is "the model never learns" by design, and the memory would be governance bookkeeping, not a frontier build. (c) TPU 8tx confidential compute for sensitive term sheets (announced Nov 9) — due 2027, no pricing, not implementable today. (d) Returning the annotated term sheet as a document via the Nov 5 Files API `fileData` change — too close to the Nov 9 restatement-watch idea, which already used that angle.
- Also noted for the draft, not the core idea: `config/models.yaml` still lists `gemini-2.5-pro` as a Gemini alternative behind `gemini-3.8-flash` primary — after the Dec 1 auto-route that alternative silently becomes the same model as the primary (checked Nov 3, decision Sheldon's). The multi-run eval is the right moment to pin the eval's model set explicitly.

## Issue draft (NOT filed — per the Oct 18 hard rule, no GitHub write during this run; filing happens from main chat on Sheldon's tap)

- Title: [build] Stop diffing luck: multi-run evals for coherence-gate
- Labels: muse + build
- Target repo: sheldongomes1/coherence-gate (the idea's own repo)

### Body

Pitched: 2026-11-10

#### Where
`coherence-gate` — new `evals/` EvalSet built from `golden/manifest.json`, wired through `src/coherence_gate/adk/app.py` (the ADK app already wraps the pipeline as SequentialAgent/ParallelAgent workflow agents), scored by `src/coherence_gate/eval/scoring.py` (`EvalResult`), and diffed by `scripts/eval_diff.py`.

#### What
Adopt ADK 2.14.0's multi-run evaluation (released Nov 7; eval modules just graduated from experimental to stable). Run `adk eval --num-runs 5 --parallelism 4` so each of the 15 golden docs is evaluated 5 times concurrently, and replace the single-pass catch rate / false-flag rate in `eval_report.md` with per-case pass rates. Extend `scripts/eval_diff.py` so a row that moves in only a minority of runs is classified as flake, not a regression — and use the new `ToolArgsMatcher` with numeric tolerance to validate the MCP booking-fetch tool's arguments instead of exact string match. While wiring it up, pin the eval's model set explicitly in `config/models.yaml` (the `gemini-2.5-pro` alternative collapses onto the `gemini-3.8-flash` primary after the Dec 1 auto-route).

#### Novel aspect
Multi-run agent evaluation: the eval stops grading one lucky trace and starts grading the agent's distribution. `MultiRunConfig` + `ToolArgsMatcher` is the frontier pattern for agentic systems — the thing being evaluated is the agent (extraction + merge + booking fetch + decision), not a single model call — and it is exactly the pattern Google just stabilized in ADK. It also turns the repo's own documented pain into a feature: the README already admits eval-diff rows move because of "extractor deadline events in one run or the other"; per-case pass rates make that flake measurable instead of hand-labelled.

#### Why it matters
A control that can't distinguish a real regression from a flaky extraction can't be trusted to gate a booking — and a hiring manager at Google reads "I made my eval repeatable before I trusted it" as the whole eval-first thesis in one line. Cost is honest: one `make eval` pass is ~$2.50, so 5 runs is ~$12.50 a cycle; parallelism keeps the wall clock near a single pass.

#### Smallest next step
`uv pip install -U "google-adk==2.14.0"`, then build one EvalSet from `golden/manifest.json` for a single golden doc (G01) and run `adk eval --num-runs 3` against the ADK app — confirm the per-case pass rate lands in the report before touching `eval_diff.py`.

## Chat message delivered (via resolution)

**Build idea for today** — Stop diffing luck: multi-run evals for coherence-gate.
- Where: `coherence-gate` — new `evals/` EvalSet from `golden/manifest.json`, through `src/coherence_gate/adk/app.py`, scored by `src/coherence_gate/eval/scoring.py`.
- What: ADK 2.14.0 (Nov 7) stabilized eval modules and added `MultiRunConfig` — `adk eval --num-runs 5 --parallelism 4` runs each of the 15 golden docs 5 times concurrently, replacing the single-pass catch/false-flag rates with per-case pass rates, and `ToolArgsMatcher` (numeric tolerance) validates the MCP booking-fetch args. `eval_diff.py` then classifies a row that moves in a minority of runs as flake, not regression.
- Novel aspect: multi-run agent evaluation — grading the agent's distribution, not one lucky trace. It's the pattern Google just made stable, and it fixes a pain the repo documents itself: eval-diff rows that move because of "extractor deadline events in one run or the other."
- Why it matters: a gate that can't tell a regression from a flake can't be trusted to block a booking — and "I made my eval repeatable before I trusted it" is the eval-first thesis in one line to a Google hiring manager.
- Smallest next step: `uv pip install -U "google-adk==2.14.0"`, build an EvalSet for one golden doc (G01), and run `adk eval --num-runs 3` to see the per-case pass rate land before touching `eval_diff.py`.

GitHub issue draft saved — it'll be filed on your next tap.
