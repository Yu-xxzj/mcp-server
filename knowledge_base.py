"""
知识库接口 — 连接 mini-agent 的知识库
复用 mini-agent 的 KnowledgeBase 实现
"""

import os
import sys
import importlib.util

# 直接加载 mini-agent 的 knowledge_base 模块（避免同名冲突）
_mini_agent_path = os.path.expanduser("~/projects/mini-agent")
_kb_module_path = os.path.join(_mini_agent_path, "knowledge_base.py")

# 用 importlib 加载，避免与当前模块名冲突
spec = importlib.util.spec_from_file_location("mini_agent_kb", _kb_module_path)
kb_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kb_module)

# 全局知识库实例，指向 ~/agent_knowledge/
_kb = kb_module.KnowledgeBase(kb_path="~/agent_knowledge")


def kb_search(query: str, top_k: int = 5) -> str:
    """在个人知识库中搜索文档"""
    return _kb.search(query, top_k)


def kb_list() -> str:
    """列出知识库中的所有文档"""
    return _kb.list_docs()
