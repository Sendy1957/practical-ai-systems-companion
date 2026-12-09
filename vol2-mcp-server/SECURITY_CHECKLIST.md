# 20-Point MCP Production Security & Threat-Model Checklist

Extracted from Appendix B of ***Model Context Protocol (MCP) in Practice*** ([Amazon `B0HV5NFBQT`](https://www.amazon.com/dp/B0HV5NFBQT)) by **Alexandru Tudorica**.

Use this audit list as your mandatory sign-off gate before deploying any MCP server to team or production environments.

## Transport & Identity Controls
- [ ] **1.** Local `stdio` servers route 100% of logs and third-party warnings strictly to `stderr`.
- [ ] **2.** Local Streamable HTTP dev servers bind strictly to `127.0.0.1` and validate incoming `Origin` headers against DNS rebinding.
- [ ] **3.** Remote Streamable HTTP servers terminate TLS 1.3 and expose `/.well-known/oauth-protected-resource` (RFC 9728).
- [ ] **4.** Every remote request verifies JWT signature, `exp`, `iss`, and strict **`aud` (RFC 8707)** matching this server's canonical URI.
- [ ] **5.** Per-tool authorization checks enforce granular least-privilege OAuth scopes (`read` separated cleanly from `write`).
- [ ] **6.** Zero static secrets, database DSNs, or bearer tokens exist in Git repos, tool schemas, or LLM system prompts.

## Backend & Input Guardrails
- [ ] **7.** All tool arguments pass strict Pydantic / Zod validation (`enum`, `pattern`, `min`/`max`, `additionalProperties: false`).
- [ ] **8.** Analytical SQL servers connect using a dedicated PostgreSQL `READ ONLY` role with `statement_timeout <= 5000ms` and hard `LIMIT` caps.
- [ ] **9.** Database writes use narrow parameterized business tools (`%s` placeholders) — never raw model-generated `UPDATE` or `DELETE` SQL.
- [ ] **10.** File system servers canonicalize symlinks via `Path.resolve()` + `is_relative_to(ROOT)` and block `.env`, `.git`, `.pem`, `.key`, and SSH files.
- [ ] **11.** REST API wrappers hardcode upstream base URLs in server env vars (blocking SSRF) and inject auth headers strictly server-side.
- [ ] **12.** All tool outputs enforce maximum row/byte ceilings so a single query cannot overflow model context or inflate token costs.

## Agentic & Supply-Chain Defenses
- [ ] **13.** The lethal trifecta is broken: no autonomous agent combines private DB reads, untrusted external text, and unapproved external egress.
- [ ] **14.** External untrusted data (emails, tickets, scraped web pages) is framed in explicit `[UNTRUSTED_EXTERNAL_DATA]` delimiters.
- [ ] **15.** Every state-changing tool sets `readOnlyHint: false` accurately and requires Host HITL approval or draft-only staging.
- [ ] **16.** Third-party community MCP servers are version-pinned, description-audited for tool poisoning, and hash-checked against rug pulls.

## Operations & Governance
- [ ] **17.** Domain failures return actionable `isError: true` guidance with zero raw stack traces or internal file paths leaked.
- [ ] **18.** Structured JSON audit logs (`corr_id`, `caller_sub`, `tool`, `duration_ms`, `outcome`) mask all sensitive argument keys.
- [ ] **19.** Production containers run as non-root UID (`10001`), drop Linux capabilities, and pass CI protocol contract tests on every merge.
- [ ] **20.** Server is cataloged in the Internal MCP Registry with a named owner, data classification, and quarterly scope-review date.
