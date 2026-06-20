#!/usr/bin/env python3
"""
MCP Server — 小珩工具集
通过 MCP (Model Context Protocol) 协议暴露 mini-agent 的工具

支持两种运行模式:
  stdio: python server.py           (默认，适合 Claude Desktop 等)
  SSE:   python server.py --sse     (HTTP Server-Sent Events)
"""

import sys
import argparse
import logging

from mcp.server.fastmcp import FastMCP

from tools import (
    get_time,
    calculate,
    web_search,
    read_file,
    list_files,
    generate_qrcode,
    TOOL_FUNCTIONS,
)
from knowledge_base import kb_search, kb_list

# ── 日志配置（输出到 STDERR，协议消息通过 STDOUT）──
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("mcp-server")

# ── 创建 MCP Server ───────────────────────────
mcp = FastMCP("小珩工具集")


# ── 工具注册 ──────────────────────────────────

@mcp.tool(description="获取当前日期和时间，格式如 '2026-06-20 10:30:00 (Saturday)'")
def get_time_tool() -> str:
    """获取当前日期和时间"""
    return get_time()


@mcp.tool(description="计算数学表达式，支持加减乘除、括号、百分号等，如 '1+2*3' 或 '(15+8)*3-20'")
def calculator(expression: str) -> str:
    """
    计算数学表达式

    Args:
        expression: 数学表达式，如 '1+2*3' 或 '(15+8)*3-20'
    """
    return calculate(expression)


@mcp.tool(description="搜索网络信息，获取最新的新闻、资料、百科等实时信息。使用 Bing 搜索引擎")
def web_search_tool(query: str, max_results: int = 5) -> str:
    """
    搜索网络信息

    Args:
        query: 搜索关键词，如 '2026年诺贝尔奖 物理学'
        max_results: 返回结果数量（默认5）
    """
    return web_search(query, max_results)


@mcp.tool(description="在个人知识库中搜索文档，找到与关键词最相关的笔记或文档片段")
def kb_search_tool(query: str, top_k: int = 5) -> str:
    """
    搜索个人知识库

    Args:
        query: 搜索关键词或问题
        top_k: 返回结果数量（默认5）
    """
    return kb_search(query, top_k)


@mcp.tool(description="列出个人知识库中的所有文档和笔记")
def kb_list_tool() -> str:
    """列出知识库中的所有文档"""
    return kb_list()


@mcp.tool(description="读取本地文件内容，支持文本文件如 .py, .txt, .json, .md 等")
def read_file_tool(path: str) -> str:
    """
    读取文件内容

    Args:
        path: 文件路径，如 '~/notes.txt' 或 '/home/yu/test.py'
    """
    return read_file(path)


@mcp.tool(description="列出指定目录下的文件和文件夹，显示名称和大小")
def list_files_tool(path: str = ".") -> str:
    """
    列出目录内容

    Args:
        path: 目录路径，默认当前目录 '.'
    """
    return list_files(path)


@mcp.tool(description="生成二维码，返回可访问的二维码图片链接。适用于分享网址、文本等信息")
def generate_qrcode_tool(text_or_url: str) -> str:
    """
    生成二维码

    Args:
        text_or_url: 要编码的文本或 URL
    """
    return generate_qrcode(text_or_url)


# ── 启动入口 ──────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="MCP Server — 小珩工具集")
    parser.add_argument(
        "--sse", action="store_true",
        help="以 HTTP SSE 模式运行（默认使用 stdio 模式）"
    )
    parser.add_argument(
        "--host", type=str, default="127.0.0.1",
        help="SSE 模式绑定的主机地址（默认 127.0.0.1）"
    )
    parser.add_argument(
        "--port", type=int, default=8000,
        help="SSE 模式绑定的端口（默认 8000）"
    )
    args = parser.parse_args()

    logger.info("🚀 MCP Server「小珩工具集」启动中...")
    logger.info(f"可用工具: {', '.join(TOOL_FUNCTIONS.keys())}")

    if args.sse:
        logger.info(f"🌐 SSE 模式: http://{args.host}:{args.port}/sse")
        mcp.run(transport="sse", host=args.host, port=args.port)
    else:
        logger.info("📟 stdio 模式 — 通过标准输入/输出通信")
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
