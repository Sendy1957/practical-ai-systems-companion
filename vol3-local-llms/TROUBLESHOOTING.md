# Local LLM Production Troubleshooting Matrix

Extracted from Appendix D of ***Local LLMs in Practice*** ([Amazon `B0HV865MB4`](https://www.amazon.com/dp/B0HV865MB4)) by **Alexandru Tudorica**.

| Symptom | First Diagnostic Command | Most Likely Root Cause | Verified Fix |
| :--- | :--- | :--- | :--- |
| **Generation crawls at `3–8 tok/s` on a fast GPU** | `ollama ps` (check `PROCESSOR` column) | Partial CPU spill (`80% GPU / 20% CPU`) because `num_ctx` or `NUM_PARALLEL` overflowed VRAM | Enable `OLLAMA_FLASH_ATTENTION=1` + `OLLAMA_KV_CACHE_TYPE=q8_0`, drop `NUM_PARALLEL=1`, or step down 1 quant (`Q6_K -> Q5_K_M`) |
| **Model ignores system prompt or forgets MCP tools mid-chat** | `ollama show <model> --parameters` | Default `num_ctx` (`2048` / `4096`) silently truncated early prompt tokens | Pin `PARAMETER num_ctx 16384` (or `32768`) inside a custom `Modelfile` |
| **15+ second pause before first token on repeat prompts** | Measure `TTFT` on consecutive runs | Cold model reload (`KEEP_ALIVE=5m`) or disabled KV prefix reuse | Set `OLLAMA_KEEP_ALIVE=30m` and enable `--cache-reuse 256` (`llama-server`) / `--enable-prefix-caching` (`vLLM`) |
| **Local JSON extraction randomly adds markdown fences or breaks syntax** | Check API payload for `format` / `response_format` | Prompt-only JSON instructions without constrained decoding | Pass JSON Schema in Ollama `format` or `llama-server` GBNF + set `temperature=0.0`, `repeat_penalty=1.02` |
| **Model repeats tokens or outputs gibberish at end of turn** | Inspect GGUF chat template & `repeat_penalty` | Wrong chat template / missing stop token OR `repeat_penalty >= 1.2` | Let runtime apply native GGUF Jinja template; lower `repeat_penalty` to `1.02–1.05` |
| **n8n returns `ECONNREFUSED 127.0.0.1:11434`** | `docker network inspect` | Used `localhost` inside n8n container instead of Docker service hostname | Connect both containers on shared bridge and call `http://ollama:11434` (or `host.docker.internal:11434`) |
| **Local RAG cites old deleted pricing or policies** | Inspect Qdrant payloads by `doc_id` | Re-ingested PDF without purging prior chunk points for `doc_id` | Run `qdrant.delete(filter doc_id)` before every upsert and skip unchanged files via SHA-256 hash |
| **CUDA `OutOfMemoryError` during Unsloth fine-tuning** | Watch `nvidia-smi` during step 1 | `per_device_train_batch_size` or `max_seq_length` too large for 12–16 GB VRAM | Drop batch size to `1` or `2`, increase `gradient_accumulation_steps`, enable `use_gradient_checkpointing="unsloth"` |
| **Remote clients fail with timeout on long local answers** | Check Caddy / Nginx proxy logs | Reverse proxy default 60s read timeout or SSE response buffering | Set `flush_interval -1` (Caddy) / `proxy_buffering off` (Nginx) and `read_timeout 180s` |
