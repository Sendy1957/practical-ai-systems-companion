"""Hardened Dual-Transport Python FastMCP Starter Server.

Companion to Book 2: Model Context Protocol (MCP) in Practice — Alexandru Tudorica.

Key production guardrails built in:
  1. 100% of logs go to stderr as structured JSON (never pollute stdio JSON-RPC frames).
  2. Strict Pydantic Field constraints + ToolAnnotations on every tool.
  3. Safe symlink-aware path canonicalization blocking .env, .git, .pem, and .key reads.
  4. Dual transport switch via MCP_TRANSPORT=stdio|http.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from typing import Annotated

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    stream=sys.stderr,
    format='{"ts":"%(asctime)s","level":"%(levelname)s","msg":"%(message)s"}',
)
logger = logging.getLogger("mcp-starter")

SAFE_ROOT = Path(os.getenv("MCP_SAFE_ROOT", "./workspace")).resolve()
BLOCKED_SEGMENTS = {".git", ".env", ".ssh"}
BLOCKED_SUFFIXES = {".pem", ".key", ".p12"}
MAX_READ_BYTES = 16_384

mcp = FastMCP("starter-domain-server")


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
    )
)
async def health_echo(
    message: Annotated[
        str,
        Field(min_length=1, max_length=200, description="Short diagnostic text to echo back."),
    ],
) -> str:
    """Verify end-to-end MCP tool invocation and return normalized text."""
    logger.info("health_echo invoked")
    return f"ACK: {message.strip()}"


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
    )
)
async def safe_read_text(
    relative_path: Annotated[
        str,
        Field(
            min_length=1,
            max_length=240,
            description="Relative path inside MCP_SAFE_ROOT (e.g., 'notes/runbook.md').",
        ),
    ],
) -> str:
    """Read a UTF-8 text file strictly inside MCP_SAFE_ROOT with symlink & secret-file protection."""
    candidate = (SAFE_ROOT / relative_path).resolve()

    if not candidate.is_relative_to(SAFE_ROOT):
        raise ValueError("Path escapes MCP_SAFE_ROOT. Provide a relative path within the allowed workspace.")

    if any(part in BLOCKED_SEGMENTS or part.startswith(".env") for part in candidate.parts):
        raise ValueError("Access to secret or VCS metadata files is blocked by policy.")

    if candidate.suffix.lower() in BLOCKED_SUFFIXES:
        raise ValueError("Reading private key material is blocked by policy.")

    if not candidate.is_file():
        raise ValueError(f"File not found inside workspace: {relative_path}")

    raw = candidate.read_bytes()[:MAX_READ_BYTES]
    text = raw.decode("utf-8", errors="replace")
    if candidate.stat().st_size > MAX_READ_BYTES:
        text += f"\n\n[Truncated at {MAX_READ_BYTES} bytes to protect context window.]"
    return text


if __name__ == "__main__":
    mode = os.getenv("MCP_TRANSPORT", "stdio").lower()
    logger.info("starting server in %s mode (root=%s)", mode, SAFE_ROOT)
    mcp.run(transport="streamable-http" if mode == "http" else "stdio")
