-- Consolidated Production Schema for AI Workflow Automation with n8n
-- Practical AI Systems Series (Book 1) — Alexandru Tudorica

CREATE EXTENSION IF NOT EXISTS vector;

-- Workflow 1: Universal Webhook Deduplication
CREATE TABLE IF NOT EXISTS intake_events (
  event_id TEXT PRIMARY KEY,
  source TEXT NOT NULL,
  email TEXT,
  payload_json JSONB NOT NULL,
  received_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Workflow 4: Support Triage Telemetry
CREATE TABLE IF NOT EXISTS support_triage_log (
  id BIGSERIAL PRIMARY KEY,
  ticket_id TEXT NOT NULL,
  category TEXT NOT NULL,
  urgency TEXT NOT NULL,
  confidence NUMERIC(4,3) NOT NULL,
  escalated BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Workflow 5: Zombie-Free RAG Corpus & Embeddings
CREATE TABLE IF NOT EXISTS kb_documents (
  doc_id TEXT PRIMARY KEY,
  doc_title TEXT NOT NULL,
  department TEXT NOT NULL,
  source_url TEXT,
  content_hash TEXT NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS kb_chunks (
  id BIGSERIAL PRIMARY KEY,
  content TEXT NOT NULL,
  metadata JSONB NOT NULL,
  embedding vector(1536)
);
CREATE INDEX IF NOT EXISTS idx_kb_chunks_doc_id ON kb_chunks ((metadata->>'doc_id'));
CREATE INDEX IF NOT EXISTS idx_kb_chunks_dept   ON kb_chunks ((metadata->>'department'));

-- Workflow 6: MCP Gateway Audit Trail
CREATE TABLE IF NOT EXISTS mcp_audit_log (
  id BIGSERIAL PRIMARY KEY,
  gateway_name TEXT NOT NULL,
  tool_name TEXT NOT NULL,
  arguments_json JSONB NOT NULL,
  status TEXT NOT NULL,
  latency_ms INTEGER,
  executed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Workflow 8: Client Onboarding Idempotency Lock
CREATE TABLE IF NOT EXISTS client_onboardings (
  deal_id TEXT PRIMARY KEY,
  customer_email TEXT NOT NULL,
  drive_folder_url TEXT,
  project_board_url TEXT,
  status TEXT NOT NULL DEFAULT 'provisioning',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Workflow 9: Competitor Intelligence Deduplication
CREATE TABLE IF NOT EXISTS intel_seen_articles (
  url_hash TEXT PRIMARY KEY,
  source_url TEXT NOT NULL,
  first_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Workflow 11: Verified Accounting Ledger
CREATE TABLE IF NOT EXISTS accounting_ledger (
  dedup_key TEXT PRIMARY KEY,
  vendor_name TEXT NOT NULL,
  invoice_number TEXT NOT NULL,
  invoice_date DATE NOT NULL,
  currency CHAR(3) NOT NULL DEFAULT 'USD',
  subtotal NUMERIC(12,2) NOT NULL,
  tax_amount NUMERIC(12,2) NOT NULL DEFAULT 0,
  grand_total NUMERIC(12,2) NOT NULL,
  status TEXT NOT NULL DEFAULT 'verified',
  archive_url TEXT,
  audit_issues JSONB DEFAULT '[]'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Chapter 10: Dead-Letter Events & Error Alert Cooldown
CREATE TABLE IF NOT EXISTS dead_letter_events (
  id BIGSERIAL PRIMARY KEY,
  workflow_name TEXT NOT NULL,
  event_id TEXT NOT NULL,
  payload_json JSONB NOT NULL,
  error_message TEXT NOT NULL,
  retry_count INTEGER NOT NULL DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'pending',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  last_attempt_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS error_alert_cooldown (
  alert_key TEXT PRIMARY KEY,
  last_notified_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
