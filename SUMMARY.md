# xhs-analytics 项目总结

## 这是什么？

一个为小红书创作者准备的数据小助手。用 Playwright 操控 Chrome 登录创作者中心，拦截真实 API，把笔记数据、账号概览、内容分析、粉丝数据都保存到本地 JSON，方便长期分析和备份。

## 项目结构

```
xhs-analytics/
├── xhs_analytics/          # 核心源码包
│   ├── api.py              # API 拦截与数据抓取
│   ├── auth.py             # 登录与 cookies 管理
│   ├── cli.py              # 命令行入口
│   ├── config.py           # 配置
│   └── __init__.py
├── tests/                  # 测试与探索脚本
├── data/                   # 输出数据（gitignored）
│   ├── raw/                # 原始 API 响应
│   │   ├── account/
│   │   ├── content/
│   │   ├── fans/
│   │   └── notes/
│   └── processed/          # 加工后的数据
│       └── notes/
├── secrets/                # 登录凭据（gitignored）
├── main.py                 # 兼容入口
├── pyproject.toml
├── requirements.txt
├── LICENSE                 # MIT
├── README.md
├── CONTRIBUTING.md
└── CHANGELOG.md
```

## 可用命令

```bash
.venv\Scripts\python.exe main.py login
.venv\Scripts\python.exe main.py notes --limit 100
.venv\Scripts\python.exe main.py account
.venv\Scripts\python.exe main.py content
.venv\Scripts\python.exe main.py stats <note_id>
.venv\Scripts\python.exe main.py trend <note_id>
.venv\Scripts\python.exe main.py fans
.venv\Scripts\python.exe main.py batch --limit 10 --interval 2
.venv\Scripts\python.exe main.py batch-trend --limit 20 --interval 2
.venv\Scripts\python.exe main.py report
.venv\Scripts\python.exe main.py report --all
```

## 数据输出位置

| 命令 | 默认输出路径 |
|------|-------------|
| `notes` | `data/raw/notes/my_notes.json` |
| `account` | `data/raw/account/account_overview.json` |
| `content` | `data/raw/content/content_analysis.json` |
| `stats <id>` | `data/raw/notes/stats/note_stats_<id>.json` |
| `trend <id>` | `data/raw/notes/trends/note_trend_<id>.json` |
| `fans` | `data/raw/fans/fans_data.json` |
| `batch` | `data/processed/notes/batch_note_stats.json` |
| `batch-trend` | `data/processed/notes/batch_trend_status.json` |
| `report` | `data/reports/summary_report.md/.html` |

## 已拿到的核心数据

- **笔记列表**：id、标题、时间、图片、点赞、收藏、评论、转发、浏览量、置顶状态、xsecToken
- **账号概览**：7 日/30 日观看、曝光、封面点击率、互动、涨粉、发布、人均观看时长及趋势
- **内容分析**：每篇笔记的曝光、阅读、封面点击率、平均观看时长、互动数
- **单篇统计**：浏览量、点赞、收藏、评论、分享、标签、分时数据
- **单篇趋势**：受众趋势（部分笔记可能暂无数据）
- **批量趋势**：自动批量抓取 trend，跳过已有数据的笔记
- **数据报告**：自动生成 Markdown/HTML 汇总报告
- **粉丝数据**：粉丝总数、新增、流失、7 日/30 日趋势

## 登录状态

✅ 已跑通。`secrets/cookies.json` 可正常恢复登录态，所有命令实测通过。

## 已知限制

1. `www.xiaohongshu.com/explore/{note_id}` 公开详情/评论暂时抓不到：创作者中心 cookies 对 www 端不生效，会重定向到登录页。
2. Windows 控制台 GBK 编码可能导致中文输出乱码，所有数据已改为写入 JSON 文件。
3. 部分新笔记的 `cover_click_rate`、`view_time_avg` 等字段可能返回 `-1`（数据未计算完成）。

## 许可证

MIT License

---

*更新时间：2026-06-12*
