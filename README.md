# Practical AI Systems — Companion Starter Stacks & Tools

Production-ready Docker Compose stacks, PostgreSQL/pgvector schemas, hardened MCP server starters, n8n workflow blueprints, security checklists, and a zero-dependency Local LLM VRAM sizing CLI.

Every template in this repository is extracted directly from the **Practical AI Systems Series** by **Alexandru Tudorica** and designed to run vendor-independently on your own workstation, home server, or private VPC.

---

## Repository Map

| Directory | What's Inside | Companion Volume |
| :--- | :--- | :--- |
| [`vol1-n8n-workflows/`](vol1-n8n-workflows/) | Self-hosted n8n Queue Mode Docker Compose (`Caddy` + `pgvector` + `Redis 7`), consolidated SQL schema (`init_automation_db.sql`), importable Workflow 1 JSON, JS Code node patterns, 15-point pre-production launch checklist | *Book 1: AI Workflow Automation with n8n* |
| [`vol2-mcp-server/`](vol2-mcp-server/) | Dual-transport (`stdio` + `streamable-http`) Python FastMCP starter with strict `stderr` JSON logging, Pydantic validation, `ToolAnnotations`, hardened read-only Docker Compose + SSE-safe Caddyfile, 20-point MCP security checklist | *Book 2: Model Context Protocol (MCP) in Practice* |
| [`vol3-local-llms/`](vol3-local-llms/) | Zero-dependency Python **VRAM & KV-Cache Calculator CLI** (`vram_calculator.py`), air-gapped split-network Docker Compose (`Ollama` + `Qdrant` + `Open WebUI` + `Caddy` Bearer Auth), pinned production `Modelfile.agent`, troubleshooting matrix | *Book 3: Local LLMs in Practice* |

---

## Quick Start

### 1. Check whether a local LLM fits 100% in your GPU VRAM (Vol. 3)

```bash
python3 vol3-local-llms/vram_calculator.py \
  --params 14 \
  --quant Q4_K_M \
  --ctx 16384 \
  --parallel 2 \
  --gpu-vram 16 \
  --bandwidth 504 \
  --rag
```

No external packages required (Python 3.10+ standard library only). Computes model weights, Q8_0 vs FP16 KV-cache overhead, CUDA/Metal scratch buffers, optional local RAG (`nomic-embed-text` + `bge-reranker-v2-m3`), CPU-spill warnings, and estimated generation speed (`tok/s`).

### 2. Inspect the hardened FastMCP starter with MCP Inspector (Vol. 2)

```bash
cd vol2-mcp-server
uv sync
npx @modelcontextprotocol/inspector uv run python server.py
```

### 3. Bootstrap self-hosted n8n Queue Mode with `pgvector` (Vol. 1)

```bash
cd vol1-n8n-workflows
cp .env.example .env
# Generate a 64-char hex encryption key: openssl rand -hex 32
docker compose up -d
```

Import `vol1-n8n-workflows/workflows/wf01_universal_intake.json` via **Workflow Menu → Import from File** and initialize your database tables with `vol1-n8n-workflows/sql/init_automation_db.sql`.

---

## Companion Books — *Practical AI Systems Series*

If you want the complete architecture diagrams, failure-mode postmortems, production benchmarks, and step-by-step walkthroughs behind these stacks:

| Volume | Title | Amazon Link | Formats |
| :--- | :--- | :--- | :--- |
| **Series** | **Practical AI Systems Series (All 3 Volumes)** | [View Full Series on Amazon](https://www.amazon.com/dp/B0HTK818PR) | Kindle / KU, Paperback, Hardcover |
| **Book 1** | *AI Workflow Automation with n8n* | [Amazon (`B0HTRV9G3G`)](https://www.amazon.com/dp/B0HTRV9G3G) | Kindle / KU, Paperback (`B0HTZKXS7P`), Hardcover (`B0HV1NH2P9`) |
| **Book 2** | *Model Context Protocol (MCP) in Practice* | [Amazon (`B0HV5NFBQT`)](https://www.amazon.com/dp/B0HV5NFBQT) | Kindle / KU, Paperback (`B0HV7RDVDL`), Hardcover (`B0HV7X5VDS`) |
| **Book 3** | *Local LLMs in Practice* | [Amazon (`B0HV865MB4`)](https://www.amazon.com/dp/B0HV865MB4) | Kindle / KU, Paperback (`B0HVBGWQRT`), Hardcover (`B0HVBKGXPW`) |

- **Author Page & Updates:** [amazon.com/author/alexandrutudorica](https://www.amazon.com/author/alexandrutudorica)

---

## License

MIT License — see [`LICENSE`](LICENSE). Use, adapt, and deploy these starter stacks freely in personal or commercial environments.
