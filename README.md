<div align="center">

# 🍠 xhs-analytics

<p><strong>一个小红书创作者的数据小助手</strong></p>

<p>
  <em>不依赖 MCP，不用折腾接口签名，<br>
  打开 Chrome 登录创作者中心，把属于你的数据悄悄带回家。</em>
</p>

<p>
  <a href="./LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-f5a623.svg?style=flat-square" alt="License: MIT">
  </a>
  <a href="https://www.python.org/downloads/">
    <img src="https://img.shields.io/badge/python-3.10%2B-3776ab.svg?style=flat-square" alt="Python 3.10+">
  </a>
  <a href="#">
    <img src="https://img.shields.io/badge/Chrome-系统自带-4285f4.svg?style=flat-square" alt="Chrome">
  </a>
</p>

</div>

---

## 🌟 这个项目能做什么？

如果你也做小红书，一定遇到过这些烦恼：

- 创作者后台数据只能看，不好批量导出
- 想对比不同笔记的曝光、阅读、点击率，只能手动翻页
- 想长期追踪自己账号的趋势，却没有原始数据

**xhs-analytics** 就是来解决这些问题的。它用 Playwright 操控你电脑上的 Chrome，像真人一样访问创作者中心，拦截页面背后的真实 API，把你的笔记数据、账号数据、粉丝数据都保存到本地 JSON。

> 💡 **核心思路**：先拿到 `note_id`，再去对应的创作者中心页面拿详细数据。这样最稳定，也不用去研究复杂的加密接口。

## 🙏 灵感来源与致谢

本项目最初的灵感来自两个优秀的 MCP 生态项目：

- **[@sillyl12324/xhs-mcp](https://github.com/ShunL12324/xhs-mcp)**：一个小红书 MCP 服务器，完整覆盖了登录、搜索、发布、互动等能力。它让我意识到创作者 workflow 可以被 AI 代理标准化地调用，也启发了 xhs-analytics 把「数据获取」这一步独立出来、做成一个可复用的本地模块。
- **[MCP-X](https://github.com/TimeCyber/MCP-X-web)**：一个企业级 AI 中台，把 MCP 协议、AIGC 创作工具和内容管理整合在一起。它让我看到创作者数据不应只停留在平台后台，而应该回流到创作者自己的知识库里，成为可校准、可迭代的资产。

xhs-analytics 不是 MCP server，而是站在它们肩膀上的一次「反向工程」尝试：
> 把平台已经有的数据，用浏览器自动化拿回来，存成本地文件，再喂给创作者自己的分析/校准/创作系统。

如果你也在做类似的事，推荐先去体验上面的项目，再根据实际需求决定是否要自研。

## ✨ 功能一览

| 功能 | 拿到什么数据 | 输出位置 |
|------|-------------|----------|
| 📝 `notes` | 已发布笔记列表，含浏览量、点赞、收藏、评论、转发、xsecToken | `data/raw/notes/my_notes.json` |
| 📊 `account` | 账号近 7 日 / 30 日概览：观看、曝光、封面点击率、互动、涨粉 | `data/raw/account/account_overview.json` |
| 🔍 `content` | 每篇笔记的曝光、阅读、封面点击率、平均观看时长、互动数 | `data/raw/content/content_analysis.json` |
| 📈 `stats` | 单篇笔记的浏览量、标签、分时 view/like/collect/share 数据 | `data/raw/notes/stats/note_stats_<id>.json` |
| 🌊 `trend` | 单篇笔记的受众趋势（阅读、互动趋势，部分笔记可能暂无数据） | `data/raw/notes/trends/note_trend_<id>.json` |
| 👥 `fans` | 粉丝总数、新增、流失，以及 7 日 / 30 日趋势 | `data/raw/fans/fans_data.json` |
| 🚀 `batch` | 基于笔记列表批量抓取每篇笔记的统计，合并输出 | `data/processed/notes/batch_note_stats.json` |
| 🌊 `batch-trend` | 批量抓取每篇笔记的受众趋势，自动跳过已有数据的 | `data/processed/notes/batch_trend_status.json` |
| 📋 `report` | 生成本地数据汇总报告（Markdown + HTML） | `data/reports/summary_report.md/.html` |
| 🌐 `login-www` | 登录小红书 www 端，保存 cookies 用于抓取评论 | `secrets/www_cookies.json` |
| 📄 `note-detail` | 抓取单篇笔记公开详情：标题、正文、互动数、top 评论 | `data/raw/notes/detail/` |
| 🔌 `adapter` | cheat-on-content 适配器：输出 `video_folder/report.md` | 由调用方指定 |

## 🖥️ 环境要求

| 项目 | 版本/说明 | 备注 |
|---|---|---|
| Python | 3.10+ | 已在 3.10.11 上验证 |
| 操作系统 | Windows 10/11 / macOS / Linux | 当前主要在 Windows 上开发和测试 |
| 浏览器 | 系统已安装 Google Chrome | Playwright 会调用系统 Chrome，不需要额外下载 Chromium |
| 网络 | 能访问 `xiaohongshu.com` | 登录和数据抓取都需要 |
| 可选 | Node.js + npm | 如果你希望把 xhs-analytics 包装成 MCP server 再接入 MCP-X 等生态 |

> 本项目**不依赖**任何小红书私有 API 或接口签名，所有数据都来自公开页面或创作者中心页面，仅供个人数据分析使用。

## 🚀 快速开始

### 安装

推荐用 [uv](https://github.com/astral-sh/uv)，国内朋友加上清华镜像：

```bash
cd xhs-analytics
uv venv .venv --python 3.10
uv pip install -r requirements.txt --index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

> 不需要额外安装浏览器，脚本会自动调用你系统里的 Google Chrome。

### 第一步：登录

```bash
.venv\Scripts\python.exe main.py login --headful
```

会弹出一个 Chrome 窗口，**扫码登录**。登录成功后，cookies 会自动保存到 `secrets/cookies.json`，下次就不用再扫了。

### 第二步：抓数据

```bash
# 笔记列表
.venv\Scripts\python.exe main.py notes --limit 100

# 账号概览
.venv\Scripts\python.exe main.py account

# 内容分析
.venv\Scripts\python.exe main.py content

# 粉丝数据
.venv\Scripts\python.exe main.py fans

# 单篇笔记统计
.venv\Scripts\python.exe main.py stats <你的笔记ID>

# 单篇笔记受众趋势（部分笔记可能暂无数据）
.venv\Scripts\python.exe main.py trend <你的笔记ID>

# 抓取单篇笔记公开详情 + top 20 评论（需要 www 端登录）
.venv\Scripts\python.exe main.py note-detail <你的笔记ID> --xsec-token <token> --max-comments 20

# 批量抓取前 10 篇笔记的统计
.venv\Scripts\python.exe main.py batch --limit 10 --interval 2

# 批量抓取 trend（跳过已有数据的）
.venv\Scripts\python.exe main.py batch-trend --limit 20 --interval 2

# 生成本地数据报告（默认 Top 10 + Latest 10）
.venv\Scripts\python.exe main.py report

# 显示全部笔记
.venv\Scripts\python.exe main.py report --all

# 自定义数量
.venv\Scripts\python.exe main.py report --top-n 20 --latest-n 5
```

所有数据都会自动分类存到 `data/` 目录下，不会乱七八糟地堆在项目根目录。

## 🎯 与 cheat-on-content 融合

xhs-analytics 可以作为 cheat-on-content 的 `xhs-explore` 数据适配器，自动为每篇笔记生成 `report.md`：

```bash
# 1. 先登录小红书 www 端（只需一次）
.venv\Scripts\python.exe main.py login-www --headful

# 2. 用 adapter 命令生成 cheat-on-content 风格的 report.md
.venv\Scripts\python.exe main.py adapter <note_id> <video_folder> --xsec-token <token>
```

已经在你的 cheat-on-content 项目里放了一个 wrapper：

```bash
cd "D:/ALL IN AI/账号计划"
bash adapters/perf-data/xhs-explore/run.sh <note_id> <video_folder>
```

它会自动从 xhs-analytics 的笔记列表里查找 `xsec_token`，然后调用 `xhs-analytics adapter` 生成 `report.md`。

## 📁 数据都存放在哪里？

```
data/
├── raw/                    # 原始 API 响应，想怎么分析就怎么分析
│   ├── account/
│   │   └── account_overview.json
│   ├── content/
│   │   └── content_analysis.json
│   ├── fans/
│   │   └── fans_data.json
│   └── notes/
│       ├── my_notes.json
│       ├── stats/
│       │   └── note_stats_<id>.json
│       └── trends/
│           └── note_trend_<id>.json
├── processed/              # 加工后的数据
│   └── notes/
│       ├── batch_note_stats.json
│       └── batch_trend_status.json
└── reports/                # 汇总报告
    ├── summary_report.md
    └── summary_report.html
```

## 🛠️ 项目结构

```
xhs-analytics/
├── xhs_analytics/          # 核心源码包
│   ├── api.py              # 拦截 API、抓取数据
│   ├── auth.py             # 登录、cookies 管理
│   ├── cli.py              # 命令行入口
│   ├── config.py           # 配置
│   └── __init__.py
├── tests/                  # 一些探索脚本
├── data/                   # 你的数据（已 gitignore）
├── secrets/                # 登录凭据（已 gitignore）
├── main.py                 # 兼容入口
├── pyproject.toml
├── requirements.txt
├── LICENSE
├── README.md
├── CONTRIBUTING.md
└── CHANGELOG.md
```

## 🤝 想一起完善？

非常欢迎！可以看看 [CONTRIBUTING.md](./CONTRIBUTING.md) 和 [CHANGELOG.md](./CHANGELOG.md)。

公开详情页（`www.xiaohongshu.com/explore/{note_id}`）的数据已打通：标题、正文、互动数无需额外登录即可获取；评论需要额外登录 www 端（`login-www`）。详细字段见 [docs/DATA_FIELDS.md](./docs/DATA_FIELDS.md)。

## 📚 数据字段说明

完整的数据字段清单见 [docs/DATA_FIELDS.md](./docs/DATA_FIELDS.md)。

## 📜 许可证

[MIT License](./LICENSE) —— 你可以自由使用、修改、分发，但请遵守小红书用户协议，只做个人数据分析用途。

---

<div align="center">

<p><strong>中文俗语：一步步来才最快。</strong></p>

<p>
  <em>拉丁古语：</em> <strong>Festina lente.</strong><br>
  <em>—— 慢慢来，反而更快抵达。</em>
</p>

</div>
