"""
工具实现 — 供 MCP Server 调用
复制自 mini-agent 的核心工具，增加二维码生成
"""

import datetime
import json
import os
import re
from typing import Any


# ── 工具实现 ─────────────────────────────

def get_time() -> str:
    """获取当前日期和时间"""
    now = datetime.datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S (%A)")


def calculate(expression: str) -> str:
    """
    计算数学表达式
    使用安全求值，只允许基础数学运算
    """
    allowed_chars = set("0123456789+-*/.()% ,e")
    for c in expression:
        if c not in allowed_chars:
            return f"错误: 表达式包含不支持的字符 '{c}'"

    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"计算错误: {e}"


def web_search(query: str, max_results: int = 5) -> str:
    """
    搜索网络信息（使用 Bing 搜索）
    返回搜索结果的标题、链接和摘要
    """
    import urllib.parse
    import subprocess

    try:
        encoded = urllib.parse.quote(query)
        url = f"https://www.bing.com/search?q={encoded}&count={max_results}"
        user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

        result = subprocess.run(
            ["curl", "-s", "--max-time", "15",
             "-A", user_agent,
             "-L", url],
            capture_output=True, text=True, timeout=20
        )
        html = result.stdout

        results = []
        # 提取搜索结果
        for block in re.findall(r'<li[^>]*class="b_algo"[^>]*>(.*?)</li>', html, re.DOTALL):
            if len(results) >= max_results:
                break
            href = ""
            href_m = re.search(r'href="(https?://[^"]+)"', block)
            if href_m:
                href = href_m.group(1)
            a_tag = re.search(r'<a[^>]*>(.*?)</a>', block, re.DOTALL)
            title = ""
            if a_tag:
                title = re.sub(r'<[^>]+>', '', a_tag.group(1)).strip()
            if not title:
                title = href.split('/')[2] if href else "链接"
            snippet = ""
            for p in re.findall(r'<p[^>]*>(.*?)</p>', block, re.DOTALL):
                s = re.sub(r'<[^>]+>', '', p).strip()
                if s:
                    snippet = re.sub(r'\s+', ' ', s)
                    break
            display = f"[{title}]({href})" if href else title
            results.append(f"{len(results)+1}. {display}\n   {snippet[:300]}")

        if results:
            return f"「{query}」的搜索结果:\n\n" + "\n\n".join(results)
        else:
            # 备选：提取所有链接
            all_links = re.findall(
                r'<a[^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>',
                html,
                re.DOTALL,
            )
            seen = set()
            for href, title in all_links:
                title = re.sub(r"<[^>]+>", "", title).strip()
                if title and len(title) > 5 and "bing.com" not in href and href not in seen:
                    seen.add(href)
                    results.append(f"{len(results)+1}. [{title}]({href})")
                    if len(results) >= max_results:
                        break
            if results:
                return f"「{query}」的搜索结果:\n\n" + "\n\n".join(results)

            return f"未找到「{query}」的相关结果"

    except Exception as e:
        return f"搜索出错: {e}"


def read_file(path: str) -> str:
    """读取指定文件的内容"""
    try:
        full_path = os.path.expanduser(path)
        if not os.path.exists(full_path):
            return f"文件不存在: {path}"
        if os.path.isdir(full_path):
            return f"{path} 是一个目录，不是文件"

        with open(full_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        lines = content.count("\n") + 1
        max_chars = 3000
        if len(content) > max_chars:
            content = content[:max_chars] + f"\n\n...（共{lines}行，仅显示前{max_chars}字符）"
        return f"文件 {path} ({lines}行):\n\n{content}"
    except Exception as e:
        return f"读取文件出错: {e}"


def list_files(path: str = ".") -> str:
    """列出目录中的文件"""
    try:
        full_path = os.path.expanduser(path)
        if not os.path.exists(full_path):
            return f"路径不存在: {path}"
        if not os.path.isdir(full_path):
            return f"{path} 不是目录"

        items = os.listdir(full_path)
        if not items:
            return f"目录 {path} 是空的"

        result = [f"📁 {path} 的内容 ({len(items)} 项):\n"]
        for item in sorted(items):
            item_path = os.path.join(full_path, item)
            if os.path.isdir(item_path):
                result.append(f"  📁 {item}/")
            else:
                size = os.path.getsize(item_path)
                if size < 1024:
                    result.append(f"  📄 {item} ({size}B)")
                else:
                    result.append(f"  📄 {item} ({size/1024:.1f}KB)")
        return "\n".join(result)
    except Exception as e:
        return f"列出目录出错: {e}"


def generate_qrcode(text_or_url: str) -> str:
    """
    生成二维码 — 返回二维码的文本/URL
    使用在线 API 生成二维码图片链接
    """
    import urllib.parse
    encoded = urllib.parse.quote(text_or_url)
    # 使用 api.qrserver.com 生成二维码
    qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={encoded}"
    return f"✅ 二维码已生成:\n内容: {text_or_url}\n二维码图片URL: {qr_url}\n（浏览器打开该链接即可查看/下载二维码）"


# ── 工具函数映射表 ─────────────────────────────

TOOL_FUNCTIONS: dict[str, Any] = {
    "get_time": get_time,
    "calculate": calculate,
    "web_search": web_search,
    "read_file": read_file,
    "list_files": list_files,
    "generate_qrcode": generate_qrcode,
}
