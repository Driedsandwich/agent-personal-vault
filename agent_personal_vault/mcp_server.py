"""Minimal raw-free MCP stdio server.

This exposes only raw-free tools. It intentionally does not expose get, env,
set, unset, or any raw-returning operation.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .consent import create_consent_request
from .resource_limits import MAX_MCP_MESSAGE_BYTES, validate_json_resources
from .vault import agent_context, check_summary, get_schema, load_store, read_store, resolve_store_path, schema_context, validate_key

PROTOCOL_VERSION = "2025-06-18"
SERVER_NAME = "agent-personal-vault"
SERVER_VERSION = __version__
VALIDATION_ERROR_MESSAGES = (
    "Invalid arguments",
    "MCP request_consent supports one-key get requests only; bulk env requests are not part of the public-alpha agent path",
    "purpose is required",
)
# An oversized frame is never parsed. Its id is read only where it is certainly the top-level one:
# right after the opening brace or right before the closing brace, with nothing but plain strings between.
_ID = rb'"id"\s*:\s*(-?(?:0|[1-9]\d{0,17})|"[ !#-\[\]-~]{0,128}")'
_PLAIN = rb'"[^"\\]*"\s*:\s*"[^"\\]*"'
_ID_FIRST = re.compile(rb'\s*\{\s*(?:' + _PLAIN + rb'\s*,\s*)*' + _ID + rb'\s*[,}]')
_ID_LAST = re.compile(rb',\s*' + _ID + rb'(?:\s*,\s*' + _PLAIN + rb')*\s*\}\s*$')


def oversized_request_id(head: bytes, tail: bytes) -> Any:
    found = _ID_LAST.search(tail[-1024:]) or _ID_FIRST.match(head[:1024])
    return json.loads(found.group(1)) if found else None


def text_json(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "content": [
            {
                "type": "text",
                "text": json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True),
            }
        ]
    }


def tool_definitions() -> list[dict[str, Any]]:
    return [
        {
            "name": "apv.schema",
            "description": "Return public schema metadata without reading stored personal values.",
            "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        },
        {
            "name": "apv.context",
            "description": "Return raw-free vault context for AI-agent planning, optionally with minimum-key task hints.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "task": {"type": "string", "description": "Optional raw-free task description for minimum-key planning hints."},
                },
                "additionalProperties": False,
            },
        },
        {
            "name": "apv.check",
            "description": "Return raw-free vault status and missing required keys.",
            "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        },
        {
            "name": "apv.list_masked",
            "description": "Return every schema key with its label, group, and filled status. No raw values are returned.",
            "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        },
        {
            "name": "apv.request_consent",
            "description": "Create a raw-free one-key consent request for later human approval. No raw values are returned.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": ["get"]},
                    "key": {"type": "string", "description": "One schema key for a get request."},
                    "purpose": {
                        "type": "string",
                        "description": "Exact reason bound to approval; only an allowlisted reason code or [redacted] is persisted and shown.",
                    },
                },
                "required": ["action", "key", "purpose"],
                "additionalProperties": False,
            },
        },
    ]


def validate_tool_arguments(name: str, arguments: dict[str, Any]) -> None:
    tools = {tool["name"]: tool for tool in tool_definitions()}
    if name not in tools:
        raise KeyError(name)

    schema = tools[name]["inputSchema"]
    properties = schema.get("properties", {})
    required = schema.get("required", [])
    if schema.get("additionalProperties") is False and any(key not in properties for key in arguments):
        raise ValueError("Invalid arguments")
    if any(key not in arguments for key in required):
        raise ValueError("Invalid arguments")

    for key, value in arguments.items():
        property_schema = properties[key]
        if property_schema.get("type") != "string" or not isinstance(value, str):
            raise ValueError("Invalid arguments")
        if "enum" in property_schema and value not in property_schema["enum"]:
            if name == "apv.request_consent" and key == "action":
                raise ValueError(VALIDATION_ERROR_MESSAGES[1])
            raise ValueError("Invalid arguments")


class MCPServer:
    def __init__(self, path: Path, schema_name: str) -> None:
        self.path = path
        self.schema_name = schema_name

    def response(self, request_id: Any, result: dict[str, Any]) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": request_id, "result": result}

    def error(self, request_id: Any, code: int, message: str) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}

    def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        arguments = arguments or {}
        validate_tool_arguments(name, arguments)
        if name == "apv.schema":
            return text_json(schema_context(self.schema_name))
        if name == "apv.context":
            store = read_store(path=self.path)
            return text_json(agent_context(store, include_path=False, path=self.path, task=str(arguments.get("task") or "")))
        if name == "apv.check":
            store = read_store(path=self.path)
            summary = check_summary(store, self.path)
            summary["raw_values_included"] = False
            summary.pop("path", None)
            return text_json(summary)
        if name == "apv.list_masked":
            store = read_store(path=self.path)
            schema = get_schema(store["schema"])
            fields = store.get("fields", {})
            payload = {
                "schema": store["schema"],
                "raw_values_included": False,
                "values": [
                    {
                        "key": key,
                        "label": spec.label,
                        "group": spec.group,
                        "filled": bool(str(fields.get(key, "")).strip()),
                    }
                    for key, spec in schema.items()
                ],
            }
            return text_json(payload)
        if name == "apv.request_consent":
            store = load_store(path=self.path)
            action = str(arguments.get("action") or "")
            if action != "get":
                raise ValueError("MCP request_consent supports one-key get requests only; bulk env requests are not part of the public-alpha agent path")
            key = validate_key(str(arguments.get("key") or ""), store["schema"])
            purpose = str(arguments.get("purpose") or "").strip()
            if not purpose:
                raise ValueError("purpose is required")
            request = create_consent_request(
                vault_path=self.path,
                action=action,
                key=key,
                purpose=purpose,
                actor="mcp",
            )
            payload = {
                "raw_values_included": False,
                "request": request,
                "next_step": "Approve or deny this request in the GUI or with `agent-personal-vault consent approve|deny`.",
            }
            return text_json(payload)
        raise KeyError(name)

    def handle(self, message: dict[str, Any]) -> dict[str, Any] | None:
        method = str(message.get("method", ""))
        request_id = message.get("id")
        if method == "notifications/initialized":
            return None
        if method == "initialize":
            return self.response(
                request_id,
                {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                },
            )
        if method == "tools/list":
            return self.response(request_id, {"tools": tool_definitions()})
        if method == "tools/call":
            params = message.get("params", {})
            if not isinstance(params, dict):
                return self.error(request_id, -32602, "Invalid params")
            try:
                arguments = params.get("arguments", {})
                if arguments is None:
                    arguments = {}
                if not isinstance(arguments, dict):
                    return self.error(request_id, -32602, "Invalid arguments")
                return self.response(request_id, self.call_tool(str(params.get("name", "")), arguments))
            except KeyError:
                return self.error(request_id, -32601, "Unknown tool")
            except ValueError as exc:
                message = str(exc)
                if message.startswith("Unknown key: "):
                    return self.error(request_id, -32602, "Unknown key")
                if message in VALIDATION_ERROR_MESSAGES:
                    return self.error(request_id, -32602, message)
                return self.error(request_id, -32602, "Invalid request")
            except Exception:
                return self.error(request_id, -32000, "Internal server error")
        return self.error(request_id, -32601, "Method not found")

    def serve(self) -> None:
        while True:
            raw_line = sys.stdin.buffer.readline(MAX_MCP_MESSAGE_BYTES + 1)
            if not raw_line:
                break
            if len(raw_line) > MAX_MCP_MESSAGE_BYTES:
                head = tail = raw_line
                while raw_line and not raw_line.endswith(b"\n"):
                    raw_line = sys.stdin.buffer.readline(MAX_MCP_MESSAGE_BYTES + 1)
                    tail = tail[-1024:] + raw_line
                print(json.dumps(self.error(oversized_request_id(head, tail), -32600, "Message too large")), flush=True)
                continue
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            try:
                message = json.loads(raw_line.decode("utf-8"))
                validate_json_resources(message)
                if not isinstance(message, dict):
                    raise ValueError("message must be an object")
                response = self.handle(message)
            except (UnicodeDecodeError, json.JSONDecodeError, RecursionError):
                response = self.error(None, -32700, "Parse error")
            except ValueError:
                response = self.error(None, -32700, "Invalid message")
            except Exception:
                response = self.error(None, -32000, "Internal server error")
            if response is not None:
                print(json.dumps(response, ensure_ascii=False), flush=True)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Run the raw-free Agent Personal Vault MCP stdio server.")
    parser.add_argument("--store", help="Override vault path.")
    parser.add_argument("--schema", default="job_hunting_profile")
    args = parser.parse_args(argv)
    try:
        path = resolve_store_path(args.store)
    except ValueError as exc:
        parser.error(str(exc))
    MCPServer(path, args.schema).serve()


if __name__ == "__main__":
    main()
