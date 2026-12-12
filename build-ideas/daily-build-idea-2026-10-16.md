# Daily build idea — 2026-10-16 run log

Anchor inventory source: ~/workspace/user/github/sheldon-ai-work.md (12 repos; KB last scanned 2026-10-12)

Repo grounding (read-only shallow clone of coherence-gate to /tmp/repo-scan, verified today):
- `scripts/deploy_agent_engine.py:95-118` — `deploy()` calls `vertexai.agent_engines.create(agent_engine=app, display_name=..., requirements=requirements(), ...)` with NO identity config; the preflight-only/no-cloud-writes discipline is committed and works (`--deploy` is explicitly the billable path).
- `src/coherence_gate/adk/app.py` — the gate as ADK SequentialAgent/ParallelAgent workflow agents; docstring explicitly notes ADK buys "a deployment target (Agent Engine), session and event plumbing".
- `src/coherence_gate/trace.py` — trace lines carry model/model_version/prompt tokens; NO field for which identity ran the step.
- `src/coherence_gate/sink/bq.py` — BQ SCHEMA has family/model/model_version/cost/outcome; NO `agent_identity` column. Provenance graph (`report/provenance.py`) answers "where did this finding come from" but not "who acted".
- Verified gap: grep for `identity_type|AGENT_IDENTITY|agent_identity|service_account` across src/, scripts/, tests/ returns NOTHING. The whole deployment shares one service account; audit-wise everything reads as "the service account did it."

Last-7d Google scan (web search + change-monitor seen.md through Oct 16 00:03):
- FRESH (1 day old, never pitched): Agent Identity on Google Cloud — part of the Gemini Enterprise Agent Platform (the renamed Vertex AI). Gives each deployed ADK agent its own cryptographically attested identity instead of a shared service account; per-agent IAM grant/deny/audit. Deploy paths documented Oct 15: SDK (`identity_type: types.IdentityType.AGENT_IDENTITY`, v1beta1), `adk deploy` + `.agent_engine_config.json`, or `agents-cli deploy --agent-identity`. Trap noted in the writeup: redeploys mint a NEW identity (old permissions don't follow) — worth knowing for the repo's preflight discipline.
- Universal Cart US launch (Oct 15, alerted) — consumer commerce, not buildable into his stack.
- Deep Review public launch (Oct 15, alerted) — document-review agents; adjacent but the repo angle is weaker (already-adjudicated product, no repo hook).
- AI news program goes global (Oct 15) — licensing/program story, not buildable.
- Argon GA wave / AI Plus Nov 13 tier change / scam defenses / OAuth agentic-client (Oct 13 alert) — all already alerted or already pitched as core features.

Prior pitches not repeated (Oct 2–15): scoring-pipeline divergence ×2 (Oct 2, Oct 12), pm-confessional stateful sessions (Oct 3) + golden search eval (Oct 14), qqq-eval-suite Managed Agent judge (Oct 5) + model-identity receipts (Oct 13), qqq-anomaly-lab durable ingestion agent (Oct 6) + TimesFM 3.0 agent (Oct 15), redink-ui eval-receipt drawer (Oct 7), ProductMangementOS antigravity triage (Oct 8), skill-gate Skill port + hook (Oct 9), portfolio-brief-gate Skill + ADK graph (Oct 10), coherence-gate Memory Bank precedent (Oct 11).

Candidates ranked (implementable today / Google-stack / frontier learning / hiring-manager signal / repo-specific):
1. coherence-gate — Agent Identity deploy + identity column in the BQ trace sink and per-deal provenance graph. CHOSEN: only repo with ADK+Agent Engine packaging committed; 1-day-old feature never pitched; verified bare spot (zero identity plumbing anywhere); the exact "receipts/audit" discipline is his brand; the twist is Google's newest agent-governance primitive.
2. pm-confessional — Agent Identity for the search API agent. TypeScript; no committed Agent Engine packaging; identity angle overlaps Oct 13's OAuth agentic-client alert. Discarded.
3. scoring-pipeline — identity on the divergence judge runs. Too close to Oct 12's ADK divergence-agent pitch. Discarded.
4. qqq-eval-suite — identity on judge runs. Too close to Oct 5/13 judge pitches. Discarded.
5. coherence-gate — OAuth agentic-client migration for its MCP booking tool. Already judged maintenance plumbing (Oct 13 run). Discarded.

Delivered: coherence-gate Agent Identity idea (shape per task body). GitHub issue NOT created (explicit-yes rule). "psis" still unconfirmed; per standing guidance, not re-asked.
