# daily-build-idea run log — 2026-10-11

## KB scan
- Read `~/workspace/user/github/sheldon-ai-work.md` (KB last scanned 2026-10-05; 12 repos).
- Prior pitches (not repeated): Oct 2 scoring-pipeline divergence agent (Vertex Gemini + receipts); Oct 3 pm-confessional Interactions sessions; Oct 4 scoring-pipeline ADK reframe; Oct 5 qqq-eval-suite Managed Agent judge; Oct 6 qqq-anomaly-lab ADK + Memory Bank checkpoint/resume; Oct 7 redink-ui eval-receipt drawer + on-demand ADK judge; Oct 8 ProductMangementOS Managed Agent (Files + Credentials APIs); Oct 9 skill-gate Workspace Skill port + post-execution verify-receipt hook; Oct 10 portfolio-brief-gate Workspace Skill + ADK 2.0 graph.
- "psis" still unconfirmed (not re-asked; per alignment synthesis, letting it sit).

## Anchor chosen: coherence-gate (first pitch for this repo)
- Scanned the actual repo (shallow clone to /tmp/repo-scan): feedback loop = `src/coherence_gate/feedback/propose.py::propose_all()` reading `feedback/feedback.jsonl`, drafting via `prompts/propose_v1.md` + LLM, writing proposal-only markdowns under `proposals/<kind>/`; apply gate = human commit + `make eval` + `make eval-diff`. ADK packaging = `src/coherence_gate/adk/app.py` (workflow agents only, no LLM planner — philosophy preserved). Verified the loop is amnesic across deals: prompt renders only the single feedback entry + that run's citations.
- 7-day release scan: Gemini agent (Oct 8, private preview — discarded for build, but its documented patterns usable); ADK MemoryService / Vertex AI Memory Bank (documented, GA, `InMemoryMemoryService` local / `VertexAiMemoryBankService` deployed — verified via Google Cloud docs + adk-samples cross-session-memory sample).

## Chosen idea (ranked #1 of 4 candidates)
Memory Bank-backed proposal precedent for the feedback loop: give `propose_all` episodic + procedural memory of past proposals (same field/kind), desk verdicts, and eval-diff outcomes; write path gated so ONLY human-committed, `make eval`-passing proposals enter memory. Precedent block injected into `propose_v1.md` via `PreloadMemoryTool`. Novel agentic aspect: governed cross-deal agent memory (learned state, not Oct 6's run-state checkpoints) with a corruption-proof write gate.
- Candidates discarded: per-section extraction sub-agents (too close to Oct 10 ADK 2.0 graph; dilutes no-planner philosophy); Gemini code-execution arithmetic re-derivation (deterministic merge already covers relations); coworker-agent delegation via Workspace chat (private preview, not implementable today).

## Delivery
- Delivered to main agent as final message in the body's required shape, ending with the GitHub-issue offer question. No issue created (explicit-yes rule).
