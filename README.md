# MCP Server · 小珩工具集

![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)
![MCP](https://img.shields.io/badge/MCP-v1.26.0-green)

基于 [MCP（Model Context Protocol）](https://modelcontextprotocol.io/) 的工具服务器，将 **mini-agent** 的核心工具暴露为标准 MCP 接口。任何支持 MCP 协议的客户端（Claude Desktop、VS Code、Cursor 等）均可直接调用。

## ✨ 可用工具

| 工具名 | 描述 | 参数 |
|--------|------|------|
| `get_time_tool` | 获取当前日期和时间 | 无参数 |
| `calculator` | 计算数学表达式 | `expression` (str) |
| `web_search_tool` | 搜索网络信息（Bing） | `query` (str), `max_results` (int, 默认 5) |
| `kb_search_tool` | 在个人知识库中检索文档 | `query` (str), `top_k` (int, 默认 5) |
| `kb_list_tool` | 列出知识库所有文档 | 无参数 |
| `read_file_tool` | 读取本地文件内容 | `path` (str) |
| `list_files_tool` | 列出目录下的文件 | `path` (str, 默认 `.`) |
| `generate_qrcode_tool` | 生成二维码 | `text_or_url` (str) |

## 🚀 快速开始

### 环境要求

- Python 3.11+
- `mcp` 包 (v1.26.0+)
- 依赖见 `requirements.txt`

### 安装

```bash
cd ~/projects/mcp-server
pip install -r requirements.txt
```

### 运行

**stdio 模式（默认，推荐给 Claude Desktop 等客户端使用）**：

```bash
python server.py
```

**HTTP SSE 模式（可通过浏览器或 HTTP 客户端访问）**：

```bash
python server.py --sse
# 默认监听 http://127.0.0.1:8000
# 自定义端口: python server.py --sse --port 8080
```

### 测试

```bash
# 测试 stdio 模式（发送 MCP ping 请求）
echo '{"jsonrpc":"2.0","id":1,"method":"ping"}' | python server.py

# 列出可用工具
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | python server.py
```

## 🔧 连接 MCP 客户端

### Claude Desktop

在 Claude Desktop 的 MCP 配置中添加：

```json
{
  "mcpServers": {
    "小珩工具集": {
      "command": "python3",
      "args": ["/home/yu/projects/mcp-server/server.py"],
      "env": {}
    }
  }
}
```

### VS Code (Cline / Continue 等插件)

在 VS Code 的 MCP 配置中添加同样格式的 stdio 配置。

### Cursor

在 Cursor 的 MCP 配置中添加指向 `server.py` 的 stdio 启动命令。

## 📁 项目结构

```
~/projects/mcp-server/
├── server.py          # MCP Server 主入口
├── tools.py           # 工具实现（独立于 mini-agent）
├── knowledge_base.py  # 知识库接口（复用 mini-agent 的 KnowledgeBase）
├── requirements.txt   # 依赖
├── README.md          # 本文件
└── .gitignore
```

## 🔗 与 mini-agent 的关系

本项目的工具实现**独立复制**自 [mini-agent](https://github.com/your-username/mini-agent) 项目，保持 API 和行为一致。

- **tools.py** — 从 mini-agent 的 `tools.py` 复制核心工具函数，去除 LLM 相关的依赖
- **knowledge_base.py** — 导入 mini-agent 的 `KnowledgeBase` 类，指向 `~/agent_knowledge/` 知识库目录

mini-agent 是完整的 AI Agent（LLM + ReAct 循环 + 工具调用），而 MCP Server 只负责**将工具以标准协议暴露**，供其他 AI 工具直接调用。

## 📝 License

MIT
