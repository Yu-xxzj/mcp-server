#!/usr/bin/env python3
"""测试 MCP Server — 发送正确的初始化 + tools/list 请求"""
import subprocess
import json

# 构造正确的 MCP 初始化 + tools/list 序列
requests = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-03-26",
        "capabilities": {},
        "clientInfo": {"name": "test-client", "version": "1.0.0"}
    }},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
        "name": "get_time_tool",
        "arguments": {}
    }},
    {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {
        "name": "calculator",
        "arguments": {"expression": "1+2*3"}
    }},
]

input_data = "\n".join(json.dumps(r) for r in requests)

result = subprocess.run(
    ["/home/yu/.hermes/hermes-agent/venv/bin/python3", "server.py"],
    input=input_data,
    capture_output=True,
    text=True,
    timeout=15,
    cwd="/home/yu/projects/mcp-server",
)

print("=== STDOUT (MCP Responses) ===")
for line in result.stdout.strip().split("\n"):
    try:
        parsed = json.loads(line)
        print(json.dumps(parsed, indent=2, ensure_ascii=False))
    except json.JSONDecodeError:
        print(line)

print("\n=== STDERR (Logs) ===")
for line in result.stderr.strip().split("\n"):
    print(line[:200])
