"""MCP (Model Context Protocol) JSON-RPC 2.0 STDIO Server for Video Adapter Tools.

Exposes all 6 `video_adapter_*` tools over standard MCP STDIO protocol so Antigravity,
Claude Code, or any MCP host can discover and call them directly.
"""
from __future__ import annotations

import json
import sys
from typing import Any

from pipeline.video_adapter_tools import TOOL_SPECS, invoke_tool


def _handle_rpc(req: dict[str, Any]) -> dict[str, Any] | None:
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "video-production-adapter", "version": "1.0.0"},
            },
        }

    if method == "tools/list":
        tools = [
            {
                "name": name,
                "description": spec["description"],
                "inputSchema": spec["input_schema"],
            }
            for name, spec in TOOL_SPECS.items()
        ]
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}

    if method == "tools/call":
        t_name = params.get("name", "")
        t_args = params.get("arguments") or {}
        envelope = invoke_tool(t_name, t_args)
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "isError": not envelope["ok"],
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(envelope, ensure_ascii=False, indent=2),
                    }
                ],
            },
        }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> None:
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            resp = _handle_rpc(req)
            if resp is not None:
                sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                sys.stdout.flush()
        except Exception as exc:
            err_resp = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse/dispatch error: {exc}"},
            }
            sys.stdout.write(json.dumps(err_resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
