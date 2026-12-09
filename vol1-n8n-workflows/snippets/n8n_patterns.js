/**
 * Reusable n8n Code Node Patterns (JavaScript / Node.js)
 * Companion to Book 1: AI Workflow Automation with n8n — Alexandru Tudorica
 */

const crypto = require('crypto');

/**
 * Pattern 1: Deterministic SHA-256 Deduplication Fingerprint
 * Use inside an n8n Code node (Run Once for Each Item) before PostgreSQL upsert.
 */
function buildDedupFingerprint(record) {
  const keySource = [
    String(record.source || '').toLowerCase().trim(),
    String(record.email || '').toLowerCase().trim(),
    String(record.subject || '').toLowerCase().trim().slice(0, 80),
  ].join('|');

  const fingerprint = crypto.createHash('sha256').update(keySource, 'utf8').digest('hex');
  return { ...record, dedup_fingerprint: fingerprint };
}

/**
 * Pattern 2: Chunk Large Arrays Into Fixed Batches
 * Prevents API rate-limit bursts and oversized LLM prompts.
 */
function chunkRecords(records, batchSize = 20) {
  const batches = [];
  for (let i = 0; i < records.length; i += batchSize) {
    batches.push({
      batch_index: Math.floor(i / batchSize) + 1,
      batch_count: Math.ceil(records.length / batchSize),
      records: records.slice(i, i + batchSize),
    });
  }
  return batches;
}

/**
 * Pattern 3: Resilient JSON Extraction Fallback
 * Strips stray markdown code fences if wrapping legacy/non-GBNF models.
 */
function safeParseLlmJson(rawText) {
  const cleaned = String(rawText || '')
    .trim()
    .replace(/^```(?:json)?\s*/i, '')
    .replace(/\s*```$/i, '')
    .trim();

  try {
    return { parsed: JSON.parse(cleaned), parse_ok: true, parse_error: null };
  } catch (err) {
    return { parsed: null, parse_ok: false, parse_error: err.message };
  }
}

module.exports = {
  buildDedupFingerprint,
  chunkRecords,
  safeParseLlmJson,
};
