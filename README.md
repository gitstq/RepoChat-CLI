<p align="center">
  <h1>🤖 RepoChat-CLI</h1>
  <strong>轻量级终端 AI 代码仓库智能问答引擎</strong><br>
  <em>Lightweight Terminal AI Code Repository Intelligent Q&A Engine</em>
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> ·
  <a href="#繁體中文">繁體中文</a> ·
  <a href="#english">English</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/Dependencies-Zero-success.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Languages-40+-orange.svg" alt="40+ Languages">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Version-v1.0.0-brightgreen.svg" alt="v1.0.0">
</p>

---

## 简体中文

> 💡 **一句话介绍**：对着你的代码仓库"说话"，它就能精准回答你的问题——函数在哪、逻辑怎么跑、架构长什么样，一问便知。

### 🌟 项目简介

RepoChat-CLI 是一款专为开发者打造的**本地代码仓库智能问答工具**。它无需安装任何第三方依赖，仅凭 Python 标准库即可对你的整个代码仓库建立语义索引，让你用自然语言提问，快速定位代码位置、理解上下文逻辑。

灵感来源于 GitHub Trending 上的 AI Agent 项目（如 Hermes Agent 的 RAG 能力），我们将目光聚焦于一个精准场景：**本地代码仓库的语义问答**。不依赖云端，不上传代码，你的代码只留在你的机器上。

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **TF-IDF + BM25 混合搜索引擎** | 双算法融合，搜索精度远超单一方案 |
| 🧠 **智能代码结构提取** | 自动识别函数、类、方法等代码实体 |
| 🌐 **支持 40+ 编程语言** | Python、JavaScript、Go、Rust、Java……统统支持 |
| 📦 **零外部依赖** | 纯 Python 标准库实现，`pip install` 都不需要 |
| 💬 **交互式 TUI 问答界面** | 终端内沉浸式对话，体验丝滑流畅 |
| 📄 **多格式输出** | 终端高亮 / JSON / Markdown，按需切换 |
| 🤖 **可选 LLM 集成** | 接入 OpenAI 兼容 API，获得 AI 增强回答 |
| 🔒 **本地隐私优先** | 所有数据本地处理，代码绝不离开本机 |
| ✂️ **智能代码分词** | camelCase / snake_case / UPPER_CASE 自动拆分识别 |
| 🎯 **代码结构感知搜索** | 函数/类定义附近的结果自动加权，优先展示 |

### 🚀 快速开始

```bash
# 1. 克隆仓库
git clone https://github.com/gitstq/RepoChat-CLI.git
cd RepoChat-CLI

# 2. 索引你的代码仓库
python repochat.py index /path/to/your/project

# 3. 用自然语言提问
python repochat.py ask "认证逻辑在哪里？"

# 4. 进入交互式问答模式
python repochat.py interactive

# 5. 以 JSON 格式输出前 10 条结果
python repochat.py ask "数据库是怎么工作的？" --format json --top 10
```

就这么简单！无需安装依赖，无需配置环境，开箱即用。

### 📋 命令列表

| 命令 | 说明 |
|------|------|
| `index` | 📂 索引代码仓库，构建语义索引 |
| `ask` | 🔍 搜索并回答你的问题 |
| `interactive` | 💬 进入交互式 TUI 问答界面 |
| `stats` | 📊 查看当前索引的统计信息 |
| `clear` | 🧹 清除索引缓存 |
| `version` | 🏷️ 查看当前版本号 |

### ⚙️ 可用选项

| 选项 | 说明 | 示例 |
|------|------|------|
| `--exclude` | 排除匹配指定模式的文件 | `--exclude "*.log"` |
| `--max-size` | 设置最大文件大小（KB） | `--max-size 500` |
| `--top` | 设置返回结果数量 | `--top 15` |
| `--format` | 输出格式（terminal / json / markdown） | `--format markdown` |
| `--llm` | 指定 LLM API 端点 | `--llm http://localhost:8080/v1` |

### 🎯 使用示例

```bash
# 索引一个项目，排除测试文件和日志
python repochat.py index ./my-project --exclude "*.test.*" --exclude "*.log"

# 搜索错误处理相关代码
python repochat.py ask "错误处理逻辑在哪里？" --top 5

# 以 Markdown 格式导出搜索结果
python repochat.py ask "API 路由定义" --format markdown

# 查看索引统计
python repochat.py stats

# 清除旧索引重新来过
python repochat.py clear
```

### 🏗️ 设计思路

- **精准场景聚焦**：不追求大而全，只做好"本地代码仓库语义问答"这一件事
- **零依赖哲学**：Python 标准库确保跨平台兼容，`python repochat.py` 直接运行
- **隐私至上**：所有数据本地处理，不上传任何代码到云端，企业级安全无忧
- **渐进增强**：核心功能开箱即用，LLM 集成作为可选增强，按需启用

### 📄 许可证

本项目基于 [MIT License](LICENSE) 开源。

### 👤 作者

**LobsterDev** — 专注开发者工具，让代码更好懂。

---

## 繁體中文

> 💡 **一句話介紹**：對著你的程式碼倉庫「說話」，它就能精準回答你的問題——函式在哪、邏輯怎麼跑、架構長什麼樣，一問便知。

### 🌟 專案簡介

RepoChat-CLI 是一款專為開發者打造的**本地程式碼倉庫智慧問答工具**。它無需安裝任何第三方依賴，僅憑 Python 標準庫即可對你的整個程式碼倉庫建立語義索引，讓你用自然語言提問，快速定位程式碼位置、理解上下文邏輯。

靈感來源於 GitHub Trending 上的 AI Agent 專案（如 Hermes Agent 的 RAG 能力），我們將目光聚焦於一個精準場景：**本地程式碼倉庫的語義問答**。不依賴雲端，不上傳程式碼，你的程式碼只留在你的機器上。

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **TF-IDF + BM25 混合搜尋引擎** | 雙演算法融合，搜尋精度遠超單一方案 |
| 🧠 **智慧程式碼結構擷取** | 自動識別函式、類別、方法等程式碼實體 |
| 🌐 **支援 40+ 程式語言** | Python、JavaScript、Go、Rust、Java……統統支援 |
| 📦 **零外部依賴** | 純 Python 標準庫實現，`pip install` 都不需要 |
| 💬 **互動式 TUI 問答介面** | 終端內沉浸式對話，體驗絲滑流暢 |
| 📄 **多格式輸出** | 終端高亮 / JSON / Markdown，按需切換 |
| 🤖 **可選 LLM 整合** | 接入 OpenAI 相容 API，獲得 AI 增強回答 |
| 🔒 **本地隱私優先** | 所有資料本地處理，程式碼絕不離開本機 |
| ✂️ **智慧程式碼分詞** | camelCase / snake_case / UPPER_CASE 自動拆分識別 |
| 🎯 **程式碼結構感知搜尋** | 函式/類別定義附近的結果自動加權，優先展示 |

### 🚀 快速開始

```bash
# 1. 複製倉庫
git clone https://github.com/gitstq/RepoChat-CLI.git
cd RepoChat-CLI

# 2. 索引你的程式碼倉庫
python repochat.py index /path/to/your/project

# 3. 用自然語言提問
python repochat.py ask "認證邏輯在哪裡？"

# 4. 進入互動式問答模式
python repochat.py interactive

# 5. 以 JSON 格式輸出前 10 條結果
python repochat.py ask "資料庫是怎麼運作的？" --format json --top 10
```

就這麼簡單！無需安裝依賴，無需配置環境，開箱即用。

### 📋 命令列表

| 命令 | 說明 |
|------|------|
| `index` | 📂 索引程式碼倉庫，建構語義索引 |
| `ask` | 🔍 搜尋並回答你的問題 |
| `interactive` | 💬 進入互動式 TUI 問答介面 |
| `stats` | 📊 查看當前索引的統計資訊 |
| `clear` | 🧹 清除索引快取 |
| `version` | 🏷️ 查看當前版本號 |

### ⚙️ 可用選項

| 選項 | 說明 | 範例 |
|------|------|------|
| `--exclude` | 排除符合指定模式的檔案 | `--exclude "*.log"` |
| `--max-size` | 設定最大檔案大小（KB） | `--max-size 500` |
| `--top` | 設定傳回結果數量 | `--top 15` |
| `--format` | 輸出格式（terminal / json / markdown） | `--format markdown` |
| `--llm` | 指定 LLM API 端點 | `--llm http://localhost:8080/v1` |

### 🎯 使用範例

```bash
# 索引一個專案，排除測試檔案和日誌
python repochat.py index ./my-project --exclude "*.test.*" --exclude "*.log"

# 搜尋錯誤處理相關程式碼
python repochat.py ask "錯誤處理邏輯在哪裡？" --top 5

# 以 Markdown 格式匯出搜尋結果
python repochat.py ask "API 路由定義" --format markdown

# 查看索引統計
python repochat.py stats

# 清除舊索引重新來過
python repochat.py clear
```

### 🏗️ 設計思路

- **精準場景聚焦**：不追求大而全，只做好「本地程式碼倉庫語義問答」這一件事
- **零依賴哲學**：Python 標準庫確保跨平台相容，`python repochat.py` 直接運行
- **隱私至上**：所有資料本地處理，不上傳任何程式碼到雲端，企業級安全無憂
- **漸進增強**：核心功能開箱即用，LLM 整合作為可選增強，按需啟用

### 📄 授權條款

本專案基於 [MIT License](LICENSE) 開源。

### 👤 作者

**LobsterDev** — 專注開發者工具，讓程式碼更好懂。

---

## English

> 💡 **TL;DR**: Talk to your codebase in plain English — find functions, understand logic, and explore architecture with a single question.

### 🌟 Introduction

RepoChat-CLI is a **local code repository intelligent Q&A tool** built for developers. It requires zero third-party dependencies — using only the Python standard library, it builds a semantic index of your entire codebase, enabling you to ask questions in natural language and instantly locate code with full context.

Inspired by AI Agent projects trending on GitHub (such as the RAG capabilities of Hermes Agent), we zero in on one precise use case: **semantic Q&A for local code repositories**. No cloud dependency, no code uploads — your code stays on your machine, period.

### ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🔍 **TF-IDF + BM25 Hybrid Search** | Dual-algorithm fusion for search accuracy far beyond single-method approaches |
| 🧠 **Smart Code Structure Extraction** | Automatically identifies functions, classes, methods, and other code entities |
| 🌐 **40+ Language Support** | Python, JavaScript, Go, Rust, Java — you name it, we support it |
| 📦 **Zero External Dependencies** | Pure Python standard library — no `pip install` needed |
| 💬 **Interactive TUI Interface** | Immersive in-terminal conversational experience |
| 📄 **Multi-Format Output** | Terminal highlighting / JSON / Markdown — switch as you need |
| 🤖 **Optional LLM Integration** | Connect to any OpenAI-compatible API for AI-enhanced answers |
| 🔒 **Privacy-First & Local** | All processing happens locally — your code never leaves your machine |
| ✂️ **Smart Code Tokenization** | Auto-splits camelCase / snake_case / UPPER_CASE for accurate matching |
| 🎯 **Structure-Aware Search** | Results near function/class definitions are automatically boosted |

### 🚀 Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/gitstq/RepoChat-CLI.git
cd RepoChat-CLI

# 2. Index your codebase
python repochat.py index /path/to/your/project

# 3. Ask a question in natural language
python repochat.py ask "Where is the authentication logic?"

# 4. Enter interactive Q&A mode
python repochat.py interactive

# 5. Export results as JSON (top 10)
python repochat.py ask "How does the database work?" --format json --top 10
```

That's it! No dependencies to install, no environment to configure — ready to run out of the box.

### 📋 Commands

| Command | Description |
|---------|-------------|
| `index` | 📂 Index a code repository and build a semantic index |
| `ask` | 🔍 Search and answer your questions |
| `interactive` | 💬 Launch the interactive TUI Q&A interface |
| `stats` | 📊 View current index statistics |
| `clear` | 🧹 Clear the index cache |
| `version` | 🏷️ Display the current version |

### ⚙️ Options

| Option | Description | Example |
|--------|-------------|---------|
| `--exclude` | Exclude files matching the given pattern | `--exclude "*.log"` |
| `--max-size` | Set maximum file size in KB | `--max-size 500` |
| `--top` | Set the number of results to return | `--top 15` |
| `--format` | Output format (terminal / json / markdown) | `--format markdown` |
| `--llm` | Specify the LLM API endpoint | `--llm http://localhost:8080/v1` |

### 🎯 Usage Examples

```bash
# Index a project, excluding test files and logs
python repochat.py index ./my-project --exclude "*.test.*" --exclude "*.log"

# Search for error handling code
python repochat.py ask "Where is the error handling logic?" --top 5

# Export search results as Markdown
python repochat.py ask "API route definitions" --format markdown

# View index statistics
python repochat.py stats

# Clear the old index and start fresh
python repochat.py clear
```

### 🏗️ Design Philosophy

- **Focused Use Case**: We don't try to do everything — we do one thing exceptionally well: semantic Q&A for local codebases
- **Zero-Dependency Principle**: Python standard library ensures cross-platform compatibility — just run `python repochat.py`
- **Privacy Above All**: All data is processed locally with zero code uploads to the cloud — enterprise-grade security, built in
- **Progressive Enhancement**: Core features work out of the box; LLM integration is an optional upgrade you enable on demand

### 📄 License

This project is open-sourced under the [MIT License](LICENSE).

### 👤 Author

**LobsterDev** — Building developer tools that make code easier to understand.
