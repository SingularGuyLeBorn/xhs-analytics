<div align="center">

# 🍠 xhs-analytics

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Chrome](https://img.shields.io/badge/Chrome-系统自带-4285F4?logo=googlechrome&logoColor=white)](#)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-2D3748.svg)](#)

**一个小红书创作者的数据小助手 —— 不依赖签名接口，把属于你的数据悄悄带回家。**

</div>

---

## ✨ 项目亮点

- **🔑 零签名破解**：不逆向 `x-s` / `x-t` / `x-s-common`，用登录态浏览器让页面自己发请求，我们只拦截返回的 JSON。
- **🌐 双端数据**：创作者中心后台（浏览/点赞/收藏/评论/分享）+ 前台公开页（标题/正文/图片/top 评论）。
- **🍪 一次登录，长期复用**：扫码登录后 cookies 持久化到 `secrets/`，后续自动恢复会话。
- **📦 批量归档**：一键把全部已发布笔记的**正文 + 图片**下载到本地，建立个人内容资产库。
- **🎯 cheat-on-content 融合**：核心能力（公开页解析、批量归档、账号汇总）已向上游官方 `xhs-explore` adapter 提 PR [#46](https://github.com/XBuilderLAB/cheat-on-content/pull/46)；本地仍保留 `adapter` 命令作为兼容入口。
- **📊 本地报告**：基于原始数据生成本地 Markdown + HTML 汇总报告，支持自定义 Top / Latest 数量。
- **🖥️ 系统 Chrome**：直接调用本机 Google Chrome，无需额外下载 Chromium。
- **🧪 测试覆盖**：核心公开页解析、API 拦截逻辑均有单元测试。

---

## 🏗️ 架构概览

```
┌─────────────────────────────────────────────────────────────────┐
│                         xhs-analytics                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   CLI 命令  ──►  Playwright + 系统 Chrome  ──►  小红书页面        │
│       │                                          │               │
│       │                                          ▼               │
│       │                              ┌──────────────────────┐   │
│       │                              │ 创作者中心 galaxy API │   │
│       │                              │ note/user/posted      │   │
│       │                              │ note_stats / detail   │   │
│       │                              └──────────┬───────────┘   │
│       │                                         │               │
│       │                              ┌──────────▼───────────┐   │
│       │                              │ 前台公开 explore 页面 │   │
│       │                              │ /api/sns/web/v1/feed  │   │
│       │                              │ /v2/comment/page      │   │
│       │                              └──────────┬───────────┘   │
│       │                                         │               │
│       ▼                                         ▼               │
│   ┌──────────────────────────────────────────────────────┐     │
│   │                 data/raw/ + data/processed/           │     │
│   │  my_notes.json / note_stats / trends / detail / archive│    │
│   └──────────────────────────┬───────────────────────────┘     │
│                              │                                  │
│           ┌──────────────────┼──────────────────┐              │
│           ▼                  ▼                  ▼              │
│   data/reports/      videos/<id>/report.md      自定义分析     │
│   summary_report.*        cheat-retro                 │        │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🖥️ 环境要求

| 项目 | 版本/说明 | 备注 |
|---|---|---|
| Python | 3.10+ | 已在 3.10.11 上验证 |
| 操作系统 | Windows 10/11 / macOS / Linux | 当前主要在 Windows 上测试 |
| 浏览器 | 系统已安装 Google Chrome | 脚本会直接调用系统 Chrome |
| 网络 | 能访问 `xiaohongshu.com` | 登录与数据抓取都需要 |
| 可选 | Node.js + npm | 只有当你想把本项目包装成 MCP server 时才需要 |

> 本项目**不依赖**任何小红书私有 API 或接口签名，所有数据均来自公开页面或创作者中心页面，仅供个人数据分析使用。

---

## 🚀 快速开始

### 1. 安装

推荐用 [uv](https://github.com/astral-sh/uv)，国内可换清华镜像：

```bash
cd xhs-analytics
uv venv .venv --python 3.10
uv pip install -r requirements.txt --index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

或者使用 pip：

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

> 不需要额外安装浏览器，脚本会自动调用你系统里的 Google Chrome。

### 2. 登录创作者中心

```bash
.venv\Scripts\python.exe -m xhs_analytics.cli login --headful
```

会弹出 Chrome 窗口，**用小红书 App 扫码登录**。登录成功后 cookies 保存到 `secrets/cookies.json`。

### 3. 抓取数据

```bash
# 已发布笔记列表（含 viewCount、xsecToken）
.venv\Scripts\python.exe -m xhs_analytics.cli notes --limit 100

# 账号概览
.venv\Scripts\python.exe -m xhs_analytics.cli account

# 内容分析
.venv\Scripts\python.exe -m xhs_analytics.cli content

# 粉丝数据
.venv\Scripts\python.exe -m xhs_analytics.cli fans

# 单篇笔记统计
.venv\Scripts\python.exe -m xhs_analytics.cli stats <note_id>

# 单篇笔记受众趋势
.venv\Scripts\python.exe -m xhs_analytics.cli trend <note_id>

# 本地汇总报告
.venv\Scripts\python.exe -m xhs_analytics.cli report
```

### 4. 批量归档正文 + 图片

```bash
.venv\Scripts\python.exe -m xhs_analytics.batch_archive --only-missing
```

输出到 `data/raw/notes/archive/<note_id>/`，包含 `note_detail.json` 和 `images/`。

### 5. 与 cheat-on-content 融合

> **2026-06-13 更新**：xhs-analytics 的公开页解析、图片下载、批量归档与账号汇总能力已迁移到 cheat-on-content 的 `xhs-explore` adapter，并提交上游 PR [#46](https://github.com/XBuilderLAB/cheat-on-content/pull/46)。改动同时保存在个人 fork 的 [`feat/xhs-explore-enhance`](https://github.com/SingularGuyLeBorn/cheat-on-content/tree/feat/xhs-explore-enhance) 分支。
> 如果你的内容项目已经安装 cheat-on-content，推荐直接使用官方 adapter；下面的本地 `adapter` 命令继续作为兼容入口保留。

```bash
# 首次登录小红书 www 端（用于评论）
.venv\Scripts\python.exe -m xhs_analytics.cli login-www --headful

# 生成 cheat-on-content 风格的 report.md
.venv\Scripts\python.exe -m xhs_analytics.cli adapter <note_id> <video_folder> --xsec-token <token>
```

上游官方 adapter 新增命令：

```bash
# 批量归档已发布笔记正文 + 图片
python "$ADAPTER/review.py" archive data/raw/notes/my_notes.json data/raw/notes/archive 50

# 账号级汇总
python "$ADAPTER/review.py" summarize reports

# 抓取单篇笔记并下载图片
XHS_DOWNLOAD_IMAGES=1 python "$ADAPTER/review.py" note <note_id>
```

---

## 📋 命令速查

| 命令 | 用途 | 输出位置 |
|---|---|---|
| `login` | 扫码登录创作者中心 | `secrets/cookies.json` |
| `login-www` | 登录小红书 www 端 | `secrets/www_cookies.json` |
| `notes` | 已发布笔记列表 | `data/raw/notes/my_notes.json` |
| `account` | 账号近 7/30 日概览 | `data/raw/account/account_overview.json` |
| `content` | 每篇笔记曝光/阅读/点击率 | `data/raw/content/content_analysis.json` |
| `stats <id>` | 单篇笔记统计 + 分时数据 | `data/raw/notes/stats/note_stats_<id>.json` |
| `trend <id>` | 单篇笔记受众趋势 | `data/raw/notes/trends/note_trend_<id>.json` |
| `fans` | 粉丝总数/新增/流失 | `data/raw/fans/fans_data.json` |
| `batch` | 批量抓取多篇笔记统计 | `data/processed/notes/batch_note_stats.json` |
| `batch-trend` | 批量抓取趋势，跳过已有数据 | `data/processed/notes/batch_trend_status.json` |
| `batch-archive` | 批量归档正文 + 图片 | `data/raw/notes/archive/<id>/` |
| `note-detail <id>` | 公开详情 + top 评论 | `data/raw/notes/detail/` |
| `adapter <id> <dir>` | cheat-on-content report | `<dir>/report.md` |
| `report` | 本地 Markdown + HTML 汇总 | `data/reports/` |

---

## 📁 数据目录结构

```
data/
├── raw/                           # 原始 API/页面数据
│   ├── account/
│   │   └── account_overview.json
│   ├── content/
│   │   └── content_analysis.json
│   ├── fans/
│   │   └── fans_data.json
│   └── notes/
│       ├── my_notes.json
│       ├── archive/
│       │   └── <note_id>/
│       │       ├── note_detail.json
│       │       └── images/
│       ├── detail/
│       │   └── note_detail_<id>.json
│       ├── stats/
│       │   └── note_stats_<id>.json
│       └── trends/
│           └── note_trend_<id>.json
├── processed/                     # 加工后的数据
│   └── notes/
│       ├── batch_note_stats.json
│       ├── batch_trend_status.json
│       ├── notes_summary.csv
│       ├── series_summary.csv
│       └── top_notes.csv
└── reports/                       # 汇总报告
    ├── summary_report.md
    └── summary_report.html
```

> `data/` 与 `secrets/` 已加入 `.gitignore`，不会随代码一起提交。

---

## 🛠️ 项目结构

```
xhs-analytics/
├── xhs_analytics/                 # 核心源码包
│   ├── __init__.py
│   ├── api.py                     # 创作者中心 API 拦截
│   ├── auth.py                    # 登录与 cookies 管理
│   ├── batch_archive.py           # 批量归档正文 + 图片
│   ├── cli.py                     # 命令行入口
│   ├── config.py                  # 路径与配置
│   ├── public_api.py              # 公开页详情 + 评论 + cheat report
│   └── report.py                  # 本地汇总报告生成
├── adapters/
│   └── xhs-explore/
│       └── run.sh                 # cheat-on-content 外部调用 wrapper
├── tests/                         # 单元测试
├── docs/
│   └── DATA_FIELDS.md             # 数据字段说明
├── data/                          # 你的数据（gitignore）
├── secrets/                       # 登录凭据（gitignore）
├── main.py                        # 兼容入口
├── pyproject.toml
├── requirements.txt
├── LICENSE
├── CHANGELOG.md
├── CONTRIBUTING.md
└── README.md
```

---

## 🧪 运行测试

```bash
# 安装 pytest
.venv\Scripts\python.exe -m pip install pytest

# 运行全部测试
.venv\Scripts\python.exe -m pytest tests/ -v
```

---

## 🗺️ 路线图

- [x] 扫码登录创作者中心并持久化 cookies
- [x] 抓取已发布笔记列表、账号概览、内容分析、粉丝数据
- [x] 单篇笔记统计与受众趋势
- [x] 批量抓取统计与趋势
- [x] 本地 Markdown + HTML 汇总报告
- [x] 小红书 www 端登录与公开详情抓取
- [x] 单篇 / 批量正文 + 图片归档
- [x] cheat-on-content adapter 融合
- [x] 向上游 cheat-on-content 提 PR（[#46](https://github.com/XBuilderLAB/cheat-on-content/pull/46)）
- [ ] 评论全量分页（受限于平台风控，持续探索）
- [ ] 更多平台适配（抖音、B 站等，视需求）
- [ ] 可视化 Dashboard

---

## 🙏 灵感来源与致谢

本项目最初的灵感来自两个优秀的 MCP 生态项目：

- **[@sillyl12324/xhs-mcp](https://github.com/ShunL12324/xhs-mcp)**：一个小红书 MCP 服务器，完整覆盖了登录、搜索、发布、互动等能力。它让我意识到创作者 workflow 可以被 AI 代理标准化地调用，也启发了 xhs-analytics 把「数据获取」这一步独立出来、做成一个可复用的本地模块。
- **[MCP-X](https://github.com/TimeCyber/MCP-X-web)**：一个企业级 AI 中台，把 MCP 协议、AIGC 创作工具和内容管理整合在一起。它让我看到创作者数据不应只停留在平台后台，而应该回流到创作者自己的知识库里，成为可校准、可迭代的资产。

xhs-analytics 不是 MCP server，而是站在它们肩膀上的一次「反向工程」尝试：

> 把平台已经有的数据，用浏览器自动化拿回来，存成本地文件，再喂给创作者自己的分析/校准/创作系统。

---

## 🤝 贡献

欢迎 Issue 和 PR！请先看 [CONTRIBUTING.md](./CONTRIBUTING.md) 和 [CHANGELOG.md](./CHANGELOG.md)。

---

## 📜 许可证

[MIT License](./LICENSE) —— 你可以自由使用、修改、分发，但请遵守小红书用户协议，只做个人数据分析用途。

---

<div align="center">

**中文俗语：一步步来才最快。**

*拉丁古语：Festina lente.* &nbsp;— 慢慢来，反而更快抵达。

</div>
