# 更新日志

所有值得注意的变化都会记录在这个文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，版本号遵循 [Semantic Versioning](https://semver.org/lang/zh-CN/)。

## [Unreleased]

### 新增

- `batch-archive` 脚本：基于 `my_notes.json` 批量归档全部已发布笔记
  - 抓取每篇笔记的标题、正文、标签、互动数、图片 URL
  - 下载图片到 `data/raw/notes/archive/<note_id>/images/`
  - 可选抓取 top 评论（`--max-comments`）
  - 支持失败重试和断点续传（`--only-missing`）
- `login-www` 命令：登录小红书 www 端并保存 cookies
- `note-detail <note_id>` 命令：抓取单篇笔记公开详情
  - 标题、正文、图片、标签、互动数（点赞/收藏/评论/转发）
  - top 高赞评论（需要 www 端登录）
  - 支持 `--view-count` 补充创作者中心浏览量以计算赞阅比等指标
- `adapter <note_id> <video_folder>` 命令：cheat-on-content 适配器入口
  - 输出 `video_folder/report.md`，直接供 cheat-retro 使用
  - 未提供 `--view-count` 时自动从创作者中心获取浏览量，并计算赞阅比/藏阅比/评阅比/享阅比
- 新增 `xhs_analytics/public_api.py`：公开详情页数据抓取与 cheat report 渲染
- 在 `adapters/xhs-explore/run.sh` 提供符合 cheat-on-content 契约的 wrapper
- 在 cheat-on-content 项目 `D:/ALL IN AI/账号计划/adapters/perf-data/xhs-explore/run.sh` 放置融合入口

### 变更

- `README.md` 补充公开详情、评论抓取与 cheat-on-content 融合说明
- `README.md` 新增「灵感来源与致谢」和「环境要求」章节

### 新增（上期）

- `trend <note_id>` 命令：获取单篇笔记受众趋势数据
- `batch-trend` 命令：批量抓取 trend，自动跳过已有有效数据的笔记
- `report` 命令：基于本地数据生成 Markdown + HTML 汇总报告
  - 支持 `--all` 显示全部笔记
  - 支持 `--top-n` / `--latest-n` 自定义数量
- 新增 `xhs_analytics/report.py` 报告生成模块

## [0.2.0] - 2026-06-12

### 新增

- 新增 `account` 命令：获取账号概览数据（7 日 / 30 日）
- 新增 `content` 命令：获取内容分析数据
- 新增 `stats <note_id>` 命令：获取单篇笔记统计
- 新增 `fans` 命令：获取粉丝数据
- 新增 `batch` 命令：批量抓取多篇笔记统计
- 新增 `data/` 目录分类：`raw/` 存放原始 API 数据，`processed/` 存放加工数据
- 新增 MIT 许可证
- 新增 `pyproject.toml` 项目配置
- 新增 `CONTRIBUTING.md` 和 `CHANGELOG.md`

### 变更

- 源码迁移到 `xhs_analytics/` 包
- `main.py` 改为兼容入口，核心 CLI 移到 `xhs_analytics/cli.py`
- 默认输出路径统一放到 `data/` 目录下，不再直接写到项目根目录
- 更新 `README.md`，使用 HTML 开头并添加开源徽章

### 修复

- 修复 Playwright API 版本差异：`expect_response` 替代 `wait_for_response`

## [0.1.0] - 2026-06-12

### 新增

- 扫码登录并保存 cookies
- 获取已发布笔记列表（含浏览量 viewCount）
- `explore` 命令：探索创作者中心 API
