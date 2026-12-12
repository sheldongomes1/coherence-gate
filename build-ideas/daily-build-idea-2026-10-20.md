# daily-build-idea — 2026-10-20 (05:00 EDT run)

## Research notes
- KB: `~/workspace/user/github/sheldon-ai-work.md` (12 repos; KB scanned 2026-10-19). Prior pitches Oct 2–19 reviewed; nothing repeated.
- Read-only GitHub API checks this morning:
  - `sheldongomes1/coherence-gate` (default branch `main`): `src/coherence_gate/adk/app.py` (ADK agent), `src/coherence_gate/triage/agent.py`, `src/coherence_gate/eval/harness.py` + `scoring.py`, `src/coherence_gate/feedback/propose.py`, `scripts/eval_diff.py`, `scripts/deploy_agent_engine.py`.
  - `feedback/propose.py` (CS8c): LLM drafts one proposal per `feedback/feedback.jsonl` entry into `proposals/<kind>/<id>.md`; "applying is a human commit followed by `make eval` and `make eval-diff`" — the repo already has a propose→human-apply→eval discipline, plus one real revert cycle (3-day tolerance proposal held/reverted). The repo's own golden evals are the ground truth Harness² lacks.
  - `google-research/harness2` (created 2026-10-06, 13,210 stars as of this morning, Apache 2.0): "Recursive Agent Harnessing for an Open World" — task-level Propose–Probe–Compose + harnessing-level recursion, eight editable components (system prompt, guardrails, memory, tool guidance, subagents, skills, scripts, plugins), OpenCode + Codex executors. README states the Compose step works "without ground-truth feedback" — verified verbatim.
- Release scan (Oct 13–20): Gemini 2.5 Pro/Flash/Flash-Lite retire on Vertex AI TODAY (Oct 20); Google now calls Vertex AI the "Gemini Enterprise Agent Platform." Gemini agent (universal agent for work) still private preview, GA expected end of Oct — below the GA bar for a build anchor. Gemini API changelog latest entry still Oct 13 (Argon GA). Nothing else new and material in the window.
- Candidates considered: (1) coherence-gate grounded recursive harnessing — CHOSEN; (2) pm-confessional retirement-day migration verifier — timely (2.5 retires today) and repo-specific (Flash→Flash Lite rerank learnings, Oct 14 golden search eval), but its agent-as-migration-verifier twist is closer to Oct 13's served-model-verification flavor; kept as a strong fallback; (3) qqq-anomaly-lab EDGAR evidence-auditor agent (read-only BQ/GCS provenance receipts blocking scoring runs on gaps) — adjacent to Oct 17's judge-as-investigator; (4) portfolio-brief-gate calibrated drafter/judge model-routing table (Gemini agent "smart routing" pattern, eval-gated) — overlaps Oct 10's ADK 2.0 graph for the same repo and coherence-gate's dual-family; (5) skill-gate continuous drift watchdog — discarded as an anchor today because the Nov 17 Gems→Skills verification is already a commissioned live ask; a separate pitch would add noise.
- "psis" status: still unconfirmed (likely ProductMangementOS); Sheldon closed its backfill issue Oct 17. Not anchored today; confirmation remains his call.

## GitHub issue draft (NOT filed — per 2026-10-18 hard rule: no GitHub writes during the 5am run)

- Target repo: `sheldongomes1/coherence-gate`
- Title: `[build] Grounded recursive harnessing: Harness² self-edits gated by golden evals`
- Labels: `muse`, `build`

### Body

**Pitched:** 2026-10-20

**Where:** `sheldongomes1/coherence-gate` — `src/coherence_gate/adk/app.py` (the ADK agent), extraction prompts (versioned, SHA-tracked), `src/coherence_gate/triage/agent.py`; gate = `make eval` over `golden/` + `scripts/eval_diff.py`.

**What:** Harness² (Google Cloud AI Research + Northwestern, open-sourced Oct 6, Apache 2.0, ~13k stars) recursively improves an agent's harness via Propose–Probe–Compose — explicitly "without ground-truth feedback." This repo has exactly what it lacks: `golden/` fixtures with planted discrepancies, a scored `make eval` run, and an adopt/reject discipline (`scripts/eval_diff.py`, `src/coherence_gate/feedback/propose.py`'s CS8c rule: apply via human commit, rerun `make eval`, review the diff). Run one Harness² cycle proposing edits to the extraction system prompt and the triage agent's booking-tool guidance; probe each candidate with `make eval`; auto-adopt only if planted-discrepancy catch-rate rises and false-flag-rate holds flat — rejected edits become regression fixtures.

**Novel aspect:** Recursive self-editing agents (task-level + harnessing-level recursion) — an agentic pattern he hasn't built with yet. Harness² exposes eight editable components (system prompt, guardrails, memory, tool guidance, subagents, skills, scripts, plugins); the BigQuery trace sink already records the behavioral traces the Probe phase needs to contrast. His twist upgrades the repo's CS8c loop from LLM-drafted proposals to a self-editing harness whose every edit must survive ground-truth evals.

**Why it matters:** It's the "Did it finish?" thesis aimed at the framework that improves agents without verification — the newsletter's natural next target ("who verifies the self-editing harness?"). Reads to a Google hiring manager as eval infrastructure for self-improving agents, not a demo.

**Smallest next step:** Point one Harness² Propose–Probe–Compose cycle at a single editable component — the extraction system prompt for one schema field — with `make eval` as the verifier; red-run once, then let it propose its first edit.

---
Filing: standing-approved 2026-10-16; files from main chat on Sheldon's tap.
