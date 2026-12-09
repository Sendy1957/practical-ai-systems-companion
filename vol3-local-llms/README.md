# Vol. 3 — Air-Gapped Local LLM Stack & VRAM Sizing CLI

Companion starter assets for ***Local LLMs in Practice*** ([Amazon `B0HV865MB4`](https://www.amazon.com/dp/B0HV865MB4)).

## Included Assets

- [`vram_calculator.py`](vram_calculator.py): Zero-dependency Python CLI estimating exact GPU VRAM / Unified Memory budget (weights + `q8_0`/`fp16` KV cache + CUDA/Metal scratch + optional local RAG embeddings/reranker) and decode speed (`tok/s`).
- [`docker-compose.yml`](docker-compose.yml): Split-network (`edge_net` + `internal: true` `airgap_net`) production stack running **Caddy (TLS + Bearer Auth)**, **Ollama (GPU + Flash Attention + Q8_0 KV Cache)**, **Qdrant**, and **Open WebUI (`OFFLINE_MODE=true`)**.
- [`Caddyfile`](Caddyfile): Bearer-authenticated reverse proxy with `flush_interval -1` so streamed tokens never stall behind proxy buffering.
- [`Modelfile.agent`](Modelfile.agent): Pinned production Ollama `Modelfile` (`num_ctx 16384`, `temperature 0.0`, `min_p 0.05`, `repeat_penalty 1.03`) for reliable tool calling & strict JSON.
- [`TROUBLESHOOTING.md`](TROUBLESHOOTING.md): Local LLM Troubleshooting Matrix (CPU spill, context truncation, cold reloads, GBNF JSON, Docker bridge hostnames, RAG ghost chunks).

## Quick Start

### 1. Size your model before downloading 20+ GB weights

```bash
python3 vram_calculator.py --params 14 --quant Q4_K_M --ctx 16384 --parallel 1 --gpu-vram 16 --bandwidth 504 --rag
```

### 2. Launch the air-gapped local stack

```bash
cp .env.example .env
# Generate a strong Bearer token: openssl rand -hex 32
docker compose up -d
```

### 3. Pin an immutable agent model tag

```bash
docker compose exec ollama ollama pull qwen2.5:14b-instruct-q4_K_M
docker compose exec ollama ollama create ops-agent:14b-v1 -f /models/Modelfile.agent
docker compose exec ollama ollama ps   # Verify 100% GPU — zero CPU spill!
```
