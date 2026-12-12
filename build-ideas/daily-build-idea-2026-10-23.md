# daily-build-idea — 2026-10-23 (05:00 EDT run)

## KB scan
- Read `~/workspace/user/github/sheldon-ai-work.md` (12 repos; KB last scanned 2026-10-19).
- Prior pitches Oct 2–22 reviewed; nothing repeated. Most recent anchors: Oct 20 coherence-gate
  (Harness² recursive harnessing), Oct 21 portfolio-brief-gate (standing watchdog + memory
  profiles), Oct 22 scoring-pipeline (Deep Review–style multi-sub-agent divergence).
- Cloned `sheldongomes1/coherence-gate` (depth 1) to verify anchor facts today.

## Anchor chosen: coherence-gate
Repo facts (verified in clone today):
- `src/coherence_gate/report/provenance.py` — per-deal provenance graph read back from
  `trace.jsonl` (docstring is explicit: "Nothing new is instrumented and nothing is recomputed,
  so drawing the graph cannot change a result"). SHA-256 via `hashlib` for receipts.
- `src/coherence_gate/trace.py` — append-only `trace.jsonl`; latency + cost computed; OpenTelemetry-shaped spans.
- `src/coherence_gate/sink/bq.py` — BigQuery trace sink via `bq` CLI (no client library, ADR-34).
- `src/coherence_gate/triage/agent.py` — ADK triage agent drafting desk queries.
- grep for kms/sign hits: no Cloud KMS, no signature scheme, no Model Armor, no OPA/policy-as-code.
  Receipts are self-attested SHA-256 lists — tamper-evident only if you trust the run machine.
- Ripe gap confirmed: the repo's whole thesis is "checked before it costs money," but its
  chain of custody is self-attested. Nothing cryptographically binds a verdict to the run,
  nothing sanitizes term-sheet/booking ingest for prompt injection, and agent tool calls carry
  no scoped identity.

## 7-day release scan (Oct 16–23, via memory + web search today)
- Project Chrysalis (Google Developers Blog, Oct 22; official reference architecture, GitHub
  reference implementation linked): governed self-evolving agents on the Gemini Enterprise
  Agent Platform + ADK + BigQuery. Four-gate defense-in-depth chain of custody: (1) Model Armor
  sanitizes ingress for prompt injection + AST sandbox visitor blocks bad code; (2) Cloud KMS
  (EC_SIGN_P256_SHA256) signs synthesized patches/distilled principles, Binary Authorization
  refuses unsigned mounts; (3) OPA Policy Controller enforces SLA guardrails; (4) dual-custody
  HITL for structural updates. **Tamper-evident auditability:** every alert sanitization, AST
  check, KMS signature, policy verdict, and HITL approval emits structured records to
  Cloud Logging. Three research pillars cited: Dream-RSI (serverless counterfactual sim in
  BigQuery), APEX (tri-level co-evolution), AgentEvolver (step-level Shapley credit).
- Agent Compute Engine (announced Oct 22 at AGNTCon + MCPCon): per-agent hardware-isolated
  microVM (Titanium IPU), fast checkpoint/pause-resume, copy-on-write shared memory (10x
  density claim), cryptographically verified agent identity + short-lived credentials,
  open-sourced Agent Substrate K8s runtime, expanded governance (token tracking, model routing,
  Ping/SailPoint IdP) extending to Cloud Run/GKE/managed endpoints. Powers Gemini internally;
  customer preview "in the coming months" — below GA bar as a direct anchor, but the identity
  pattern is implementable today as scoped credentials.
- OpenAI GPT-6 (Astra/Luna/Sol) private preview in Google Cloud Model Garden (Oct 22) —
  preview-only, below bar.
- Nothing else new in window (Gemini API changelog latest remains Oct 13 Argon GA;
  deprecations page rows unchanged; no new October DeepMind blog posts).

## Candidates (ranked)
1. CHOSEN — coherence-gate: Chrysalis-style chain of custody for the deal gate. Distinct from
   Oct 20's pitch (Harness² self-editing of prompts; this is governance/cryptography, not
   self-improvement). Depends on coherence-gate's actual code: provenance graph + trace sink
   already emit the records to sign; triage agent already has tool calls to scope.
2. qqq-anomaly-lab: EDGAR evidence-auditor with KMS-signed ingestion receipts blocking scoring
   runs on fetch gaps — weaker novelty (adjacent to Oct 17's judge-as-investigator and Oct 20's
   noted fallback), and the tamper-evident angle lands harder where money is on the line
   (coherence-gate's explicit thesis).
3. redink-ui: per-company quarter-over-quarter delta view — weaker Google-stack alignment,
   no real agentic twist available in window.

## GitHub issue draft (NOT filed — per 2026-10-18 hard rule: no GitHub writes during the 5am run)

- Target repo: `sheldongomes1/coherence-gate`
- Title: `[build] Cryptographic chain of custody: KMS-signed deal receipts + policy-as-code gates`
- Labels: `muse`, `build`

### Body

**Pitched:** 2026-10-23

**Where:** `sheldongomes1/coherence-gate` — new module `src/coherence_gate/govern/chain_of_custody.py`
wiring into `src/coherence_gate/pipeline.py` (verdicts), `src/coherence_gate/triage/agent.py`
(desk-query drafts + MCP booking-fetch tool calls), `src/coherence_gate/report/provenance.py`
(sign each graph node), and `src/coherence_gate/sink/bq.py` (add a Cloud Logging sink sibling).

**What:** Google's Project Chrysalis (published Oct 22, official reference architecture on the
Gemini Enterprise Agent Platform + ADK + BigQuery, GitHub reference linked) defines a four-gate
defense-in-depth chain of custody, with **tamper-evident auditability**: every sanitization,
KMS signature, policy verdict, and HITL approval emits structured records to Cloud Logging.
This repo is the place it belongs: its thesis is literally "checked before it costs money,"
but its receipts today are self-attested SHA-256 lists. Build: (1) Cloud KMS asymmetric key
signs (EC_SIGN_P256_SHA256) the per-deal verdict record — AUTO_CLEAR or typed findings — plus
each triage desk-query draft; provenance-graph nodes link to the signatures; (2) an OPA-style
policy-as-code gate (deterministic, versioned rules in `config/policies/`): no desk query
leaves the agent unless every finding cites verbatim evidence — code decides, exactly the
repo's doctrine; (3) Model Armor sanitization on term-sheet and booking-record ingest, because
a hostile term sheet with an embedded instruction is a live attack surface on the verdict;
(4) scoped short-lived credentials for the MCP booking-fetch tool call, mirroring Agent Compute
Engine's cryptographically-verified agent identity pattern (announced Oct 22, GA later —
the identity pattern is implementable today). All GA, priced, and buildable now; ADK/Agent
Engine/BigQuery/Cloud Logging/Cloud KMS all stay inside his existing stack.

**Novel aspect:** Governed, self-auditing agents — the frontier pattern from Chrysalis that he
hasn't built with yet. His receipts graduate from "hashes we computed" to "signatures only
the enterprise key ring can mint," and policy-as-code replaces prose guardrails with
deterministic, versioned enforcement. The dual-custody HITL already exists in his feedback
loop (`feedback/propose.py` CS8c: human commit + `make eval` before adopt); this gives that
custody a cryptographic receipt. It also teaches the audit-plane discipline Google's own
agent-governance announcements (Oct 22: token tracking, model routing) are pushing to
Cloud Run, GKE, and managed endpoints.

**Why it matters:** It's his "Did it finish?" thesis upgraded: verification of the verifier's
receipts, now cryptographically. Reads to a Google hiring manager as the exact governance
surface the Agent Platform team is building — agent identity, tamper-evident audit trails,
policy-as-code — applied to financial model risk, which is his CFA edge. Not a demo of a
framework; infrastructure for the framework.

**Smallest next step:** Sign one thing end-to-end — the per-deal verdict line in
`pipeline.py` — with a Cloud KMS asymmetric key, emit the signed record to Cloud Logging,
and render the signature + verification status in the desk view; red-run once before
widening to desk queries and tool calls.

---
Filing: standing-approved 2026-10-16; files from main chat on Sheldon's tap.
