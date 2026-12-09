# Vol. 1 — Self-Hosted n8n Queue Mode & Production Workflow Blueprints

Companion starter assets for ***AI Workflow Automation with n8n*** ([Amazon `B0HTRV9G3G`](https://www.amazon.com/dp/B0HTRV9G3G)).

## Included Assets

- [`docker-compose.yml`](docker-compose.yml): Self-hosted **Caddy TLS + PostgreSQL (`pgvector:pg16`) + Redis 7 Queue Mode + n8n Main + Worker** stack.
- [`sql/init_automation_db.sql`](sql/init_automation_db.sql): Consolidated PostgreSQL schema for webhook deduplication, support triage telemetry, zombie-free RAG embeddings (`pgvector`), MCP audit trail, accounting ledger, and dead-letter queues.
- [`workflows/wf01_universal_intake.json`](workflows/wf01_universal_intake.json): Importable Workflow 1 skeleton (**Fast-Ack HTTP `202` + Canonical Normalization**).
- [`snippets/n8n_patterns.js`](snippets/n8n_patterns.js): Reusable Code node patterns (SHA-256 deduplication fingerprint, fixed-size array chunking, strict JSON fallback parser).

## Quick Start

```bash
cp .env.example .env
# Edit .env and generate N8N_ENCRYPTION_KEY via: openssl rand -hex 32
docker compose up -d
```

PostgreSQL automatically runs `sql/init_automation_db.sql` on first boot. Then import `workflows/wf01_universal_intake.json` via **Workflow Menu → Import from File**.

## 15-Point Pre-Production Launch & Security Checklist

1. **Trigger Security:** Every public Webhook or MCP Server Trigger enforces HMAC signature verification, Bearer Auth, or Header Auth.
2. **Fast Webhook Acknowledgment:** Slow flows return HTTP `202` within `< 1 second` via `Respond to Webhook` before LLM or enrichment steps.
3. **Production URL Verified:** External callers point to `/webhook/` (never `/webhook-test/`).
4. **Canonical Normalization:** An `Edit Fields (Set)` layer immediately after intake cleans casing, trims whitespace, and establishes one JSON contract.
5. **Idempotency Enforced:** Duplicate deliveries are caught via PostgreSQL `UNIQUE (event_id)` or `ON CONFLICT DO NOTHING`.
6. **Zero Hard-Coded Secrets:** All keys and passwords live inside n8n Credentials or environment variables.
7. **Least-Privilege Credentials:** Every connected OAuth or API token holds the narrowest required scope.
8. **Strict LLM Output Contracts:** Every LLM node driving downstream branches uses a `Structured Output Parser` and explicit JSON schema.
9. **Agent Iteration & Timeout Caps:** Every `AI Agent` node caps `Max Iterations` (`4–6`), and Workflow Settings enforces Execution Timeout (`120–300s`).
10. **Prompt-Injection Fencing:** Untrusted external text is stripped, truncated, and wrapped in `<untrusted_input>` delimiters behind read-only tools or human approval.
11. **Deterministic Verification:** Financial totals, scores, URLs, and dates are verified in SQL/Code rather than trusted from model prose.
12. **Rate-Limit & Retry Hygiene:** HTTP nodes configure `Timeout`, `Retry On Fail` (3–4 tries), pagination caps, and batch pacing.
13. **Error Workflow Attached:** *Workflow Settings → Error Workflow* routes failures to a centralized `Global Error Handler` with alert cooldown and dead-letter logging.
14. **Spend Ceilings Active:** Hard monthly LLM spend caps and billing alerts are active, with fast/local models handling high-volume classification.
15. **Edge-Case Replay Tested:** Verified with pinned sample payloads covering empty inputs, malformed records, duplicate event IDs, and simulated API timeouts.
