# daily-build-idea — 2026-11-16 (05:00 EST run)

## KB scan
- Read `~/workspace/user/github/sheldon-ai-work.md` (KB last scanned
  2026-11-09; surface-ledger ADRs to 0026, 220 tests, Vertex AI notes
  90% first-pass, 18/18 verified).
- Prior pitches Oct 2–Nov 15 reviewed; nothing repeated. Most recent
  anchors: Nov 10 coherence-gate, Nov 11 qqq-eval-suite, Nov 12
  portfolio-brief-gate, Nov 13 redink-ui, Nov 14 pm-confessional,
  Nov 15 surface-ledger. **skill-gate rested 10 days** (last used
  Nov 6) — longest rest — but the feature fit below is decisively
  coherence-gate's, and the body says pick the ripest gap, not the
  longest rest.

## Anchor chosen: coherence-gate (term sheet vs booking record)
Repo facts (verified in a fresh read-only clone today, 2026-11-16):
- `src/coherence_gate/adk/app.py` — ADK app, SequentialAgent /
  ParallelAgent workflow agents over the same pipeline functions;
  explicitly no LLM planner ("models extract and explain; code
  decides"); Agent Engine path only, `uv pip install google-adk`;
  acceptance test asserts the ADK path and the direct path produce
  identical findings, lanes, and attestation hashes.
- `src/coherence_gate/booking/mcp_server.py` — stdio MCP server
  exposing the books-and-records store as one tool,
  `booking_lookup(trade_id)`. Docstring: "In a bank this process
  is replaced by the real books-and-records MCP endpoint; the
  client and the pipeline do not change."
- `scripts/deploy_agent_engine.py` — deploys the ADK app to Vertex
  AI Agent Engine (preflight by default, `--deploy` behind a flag);
  "make deploy-service on Cloud Run is what serves the demo."
- `src/coherence_gate/sink/bq.py` — BigQuery trace sink.
- README: live Cloud Run demo
  (`gcloud run deploy coherence-gate-demo --source .`, Dockerfile
  at root); "ADK packaging for Agent Engine, and a BigQuery trace
  sink."
- Latest commit still 2026-09-14 (`b110dbe`, v0.3.0) — no repo
  changes since the Nov 10 check.
- Grep confirms ZERO mentions of self-hosted / managed agent
  anywhere in the repo — clean gap.
- THE GAP — the gate has two deployment shapes and both stop at
  the same wall for a real desk: the Cloud Run demo runs the
  service Sheldon controls, and the Agent Engine path has Google
  host the agent loop — but the booking record lives behind an
  internal books-and-records MCP endpoint, and a managed agent on
  Google's infra can only reach it if the bank exposes it. The
  stdio MCP server makes the wall concrete: a Google-hosted
  sandbox cannot spawn a stdio process against an internal store.
  The repo's own docstring names the deployment that is missing
  ("replaced by the real books-and-records MCP endpoint") without
  saying where that endpoint's agent executes.

## 7-day release scan (Nov 9–16, memory + web search today)
- **Gemini Managed Agents: self-hosted environments (Nov 11)** —
  THE hook, still unused in any pitch. Shipped Nov 11, corroborated
  Nov 15 against the official Gemini API docs page (per MEMORY.md),
  and re-verified today via the Nov 11 ai-primer story: POST
  /v1beta/environments with {"mode": "self_hosted"} returns an
  environment ID + environment-scoped key (returned once); a worker
  runs `gemini-api environments connect` inside the execution
  environment over outbound HTTPS only, no inbound firewall ports;
  the app passes the bare environment ID when creating an
  interaction; Google holds the interaction queue, the registered
  environment supplies the compute. Launch partners: Vercel, Modal,
  Daytona, Fly.io, Google Cloud, Cloudflare, E2B — and Google's
  provider guide covers Cloud Run, where coherence-gate already
  deploys. Egress proxy injects credentials on the way out, so
  secrets never enter the sandbox; network allowlists. Environment
  compute not billed during preview; model tokens only. Environments
  and managed agents are in preview — public docs + CLI, so
  implementable today, with the preview caveat stated honestly.
- Nothing else new Nov 15–16: today's searches surface only
  Hydrogen re-coverage, the Nov 16 Pixel Drop (Gemini Intelligence
  on Pixel — consumer, no repo fit), Gemini app Wallet tools (Nov
  13, consumer, read-only), and Gemini Glasses preorders (Nov 15,
  consumer). ADK 2.14.1 (Nov 12) used Nov 14; Agent Gateway
  cross-cloud Limited Preview (Nov 11) still behind a request form.
- Distinction from the Nov 14 candidate 3 (ADK 2.14 execution
  environments/sandboxes for coherence-gate, passed over as a
  deployment migration): that feature sandboxes tool execution
  *inside the ADK runtime Sheldon already runs* — a hardening
  detail. Self-hosted Managed Agents environments change *who can
  run the gate at all*: a Google-managed agent loop whose tools
  execute inside the firm's boundary against an internal booking
  system, without the bank exposing it. New deployment shape that
  unlocks the real-desk use case, not a hardening of the existing
  one. Also distinct from the Nov 6 skill-gate pitch, whose managed
  agent ran in Google's sandbox: the Nov 11 capability is precisely
  the difference — the agent loop stays managed, the execution
  moves into the developer's environment.

## Candidates (ranked)
1. CHOSEN — coherence-gate: a managed agent whose tools execute in
   a self-hosted environment on Cloud Run, so the MCP booking
   lookup runs inside the firm's boundary. Depends on actual repo
   facts: the stdio MCP booking server + its "real books-and-records
   MCP endpoint" docstring, the two existing deployment shapes
   (Cloud Run demo, Agent Engine path) that both stop at the
   internal-system wall, the Dockerfile-at-root Cloud Run deploy the
   provider guide matches, and the BigQuery trace sink the
   evidence still lands in. No other repo has an internal-system
   tool whose deployment the feature exists to unlock.
2. skill-gate: self-hosted sandbox to execute skills under
   verification (untrusted skill code isolation). Passed over:
   Nov 6 already used the managed-agent Interactions API angle
   for this repo (file-native sessions); a second managed-agents
   pitch to the same repo in 10 days, and the verifier's trust
   boundary is about the skill's outputs, not code execution.
3. qqq-anomaly-lab: restatement-watch agent in a self-hosted env.
   Passed over: Nov 9 draft already puts that agent on Agent
   Engine; EDGAR is public data and BigQuery is Google's cloud,
   so there is no internal boundary for a self-hosted environment
   to protect.
4. ProductMangementOS: managed agent over the local MCP task
   server in a local self-hosted environment. Passed over: "psis"
   still unconfirmed; no multi-turn sessions exist to remember
   across; personal-task data is the weakest governance story.
5. surface-ledger: Hydrogen bakeoff for the AI commit-note
   generator (18-note golden set, 90% first-pass). Passed over:
   used yesterday (Nov 15); third model-swap idea in a row; a
   bakeoff re-measures a verified generator rather than building
   a new capability.

## Chosen idea (ranked #1 of 5 candidates)
Title: [build] Run the gate inside the bank's boundary: a managed agent in a self-hosted environment

## Issue draft (saved, NOT filed — hard rule 2026-10-18)
- Title: `[build] Run the gate inside the bank's boundary: a managed agent in a self-hosted environment`
- Labels: muse + build
- Target repo: sheldongomes1/coherence-gate (the idea's own repo)
- Body sections: Pitched (2026-11-16), Where, What, Novel aspect,
  Why it matters, Smallest next step — full text in the chat message below.

## Chat message delivered (via run result; filing NOT attempted)
**Build idea for today** — Run the gate inside the bank's boundary: a managed agent in a self-hosted environment.
- Where: coherence-gate — new `scripts/managed_env.py` (registers the environment: POST /v1beta/environments {"mode": "self_hosted"}, then runs `gemini-api environments connect` inside the Cloud Run service the demo already deploys with `gcloud run deploy coherence-gate-demo --source .`), with the booking MCP server in `src/coherence_gate/booking/mcp_server.py` running inside that environment, and the Interactions API call passing the bare environment ID. The ADK app in `src/coherence_gate/adk/app.py` stays the Agent Engine path — this is the managed-agent shape alongside it.
- What: The gate has two deployment shapes and both stop at the same wall: the Cloud Run demo and the Agent Engine path can both run the pipeline, but neither can touch a real desk's booking record, because that record lives behind an internal books-and-records MCP endpoint — and the booking server is a stdio process, which a Google-hosted sandbox can't even spawn. Gemini's Nov 11 self-hosted environments close that wall: Google manages the agent loop and holds the interaction queue, while the agent's tools execute inside an environment you control — the Cloud Run service you already deploy. The MCP booking server runs inside it, the booking record never leaves the firm's boundary, and the egress proxy injects credentials on the way out so secrets never enter the sandbox. The decision still comes from `pipeline._complete` — the managed agent is the operator around the fixed DAG, not a planner — and the traces still land in the BigQuery sink.
- Novel aspect: Managed agents with developer-owned execution — the Nov 11 capability that splits the agent in two: Google's loop, your compute. It's the frontier version of "the control runs where the data lives": the agent executes against an internal system without the bank exposing it, over outbound HTTPS only with no inbound firewall ports, and environment compute isn't billed during preview. No managed-agent code exists in the repo today, and the repo's own docstring ("in a bank this process is replaced by the real books-and-records MCP endpoint") names exactly the deployment this enables.
- Why it matters: A term-sheet control a bank can't deploy against its own booking system is a demo, not a control — and to a Google hiring manager it reads as: he took the agent Google shipped last week and ran it inside the boundary a bank would actually require, with the decision still made by deterministic code.
- Smallest next step: Don't wire the agent yet — prove the boundary first. Create the environment (POST /v1beta/environments {"mode": "self_hosted"}), run `gemini-api environments connect` in a local Docker container mounting the repo, and make one Interactions API call with the `booking_lookup` tool for a single golden trade id; the booking record must come back from inside the environment, and the finding must match the direct path's. One lookup proves the topology before you move the agent.
GitHub issue draft saved — it'll be filed on your next tap.

## Open follow-ups carried forward
- signal-intelligence-system Decisions-API bakeoff: still blocked on
  the Nov 4 Jev promotion-gate draft landing + the Jev identity
  question (TypeSafe Jev 1.14 vs Sheldon's Jev). Do not pitch until
  both resolve.
- pm-confessional Dec 1 threshold re-derivation — folded into the
  Nov 14 draft (ADK harness sweep on Hydrogen). Closes when that
  draft is filed; Dec 1 is 15 days out.
- surface-ledger + Hydrogen bakeoff for AI commit notes kept as a
  candidate for a later run.
- "psis" anchor still unconfirmed with Sheldon (ProductMangementOS
  assumed, last pitched Oct 30).
