# Vol. 2 — Hardened Dual-Transport MCP Server Starter

Companion starter assets for ***Model Context Protocol (MCP) in Practice*** ([Amazon `B0HV5NFBQT`](https://www.amazon.com/dp/B0HV5NFBQT)).

## Included Assets

- [`server.py`](server.py): Dual-transport (`stdio` + `streamable-http`) Python FastMCP starter with strict `stderr` structured JSON logs, Pydantic `Field` bounds, `ToolAnnotations`, and symlink/secret-safe file reading.
- [`pyproject.toml`](pyproject.toml): Minimal Python 3.12+ dependency definition (`mcp[cli]`, `pydantic`, `httpx`).
- [`docker-compose.yml`](docker-compose.yml) + [`Caddyfile`](Caddyfile): Hardened container stack (`read_only: true`, `cap_drop: ALL`, `flush_interval -1` for unbuffered SSE streams).
- [`SECURITY_CHECKLIST.md`](SECURITY_CHECKLIST.md): Complete 20-Point MCP Production Security & Threat-Model Checklist.

## Quick Start (Local `stdio` + MCP Inspector)

```bash
uv sync
npx @modelcontextprotocol/inspector uv run python server.py
```

## Quick Start (`streamable-http` mode)

```bash
MCP_TRANSPORT=http MCP_SAFE_ROOT=./workspace uv run python server.py
```

### Claude Desktop / Cursor Client Config Example

```json
{
  "mcpServers": {
    "starter-domain-server": {
      "command": "uv",
      "args": ["--directory", "/ABSOLUTE/PATH/TO/vol2-mcp-server", "run", "python", "server.py"],
      "env": {
        "MCP_SAFE_ROOT": "/ABSOLUTE/PATH/TO/ALLOWED/WORKSPACE",
        "LOG_LEVEL": "INFO"
      }
    }
  }
}
```
