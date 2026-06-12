# xhs-analytics 实现计划

## 项目位置
`D:\xhs-analytics` 已初始化 git，源码从原 `D:\ALL IN AI\账号计划\xhs-tool` 迁移过来。

## 当前状态
- 已能登录创作者中心并保存 cookies。
- 已能抓取笔记列表（`my_notes.json`），包含 viewCount / likes / commentsCount / sharedCount / collectedCount / xsecToken。
- `auth.py` 已修复 Playwright 生命周期：返回 `BrowserSession`，使用完毕后调用 `session.close()`。

## 已确认的关键 URL

| 页面 | URL |
|------|-----|
| 登录后首页 | `https://creator.xiaohongshu.com/new/home` |
| 笔记管理 | `https://creator.xiaohongshu.com/new/note-manager` |
| 公开笔记详情（含评论） | `https://www.xiaohongshu.com/explore/{note_id}?xsec_token={token}&xsec_source=pc_creatormng` |
| 账号概览 | `https://creator.xiaohongshu.com/statistics/account/v2` |
| 内容分析（曝光/观看/封面点击率等） | `https://creator.xiaohongshu.com/statistics/data-analysis` |
| 粉丝数据 | `https://creator.xiaohongshu.com/statistics/fans-data` |
| 单篇笔记数据详情 | `https://creator.xiaohongshu.com/statistics/note-detail?noteId={note_id}` |

## 下一步实现

### 1. 公开笔记详情与评论
- 新增 `get_note_public_detail(note_id, xsec_token)`：
  - 用 Playwright 打开 `www.xiaohongshu.com/explore/{note_id}?xsec_token=...&xsec_source=pc_creatormng`
  - 等待页面稳定后拉取 HTML
  - 正则提取 `window.__INITIAL_STATE__`
  - 将 `undefined/NaN/Infinity` 替换为 `null` 后 JSON 解析
  - 返回：笔记正文、图片/视频、标签、互动数、评论列表（含子评论）
- 注意：页面加载后可能有跳转，需用 `wait_until='networkidle'` 并做重试。

### 2. 单篇笔记统计数据
- 新增 `get_note_statistics(note_id)`：
  - 登录状态下打开 `https://creator.xiaohongshu.com/statistics/note-detail?noteId={note_id}`
  - 监听 `creator.xiaohongshu.com/api/galaxy/...` 相关 API
  - 解析并返回：曝光、观看、封面点击率、点赞、评论、收藏、分享、完播率等
- 若 API 不稳定，可兜底解析页面中的 `__INITIAL_STATE__` 或 DOM 文本。

### 3. 账号概览与内容分析
- 新增 `get_account_overview()`：访问 `statistics/account/v2`，抓取观看/互动/涨粉/发布数据。
- 新增 `get_content_analysis()`：访问 `statistics/data-analysis`，抓取近期笔记的曝光、观看、封面点击率等指标。

### 4. CLI 扩展
在 `main.py` 中新增子命令：
- `detail <note_id>`：抓取单篇公开详情与评论，保存到 `note_detail_{id}.json`。
- `stats <note_id>`：抓取单篇笔记创作者中心统计，保存到 `note_stats_{id}.json`。
- `account`：抓取账号概览，保存到 `account_overview.json`。
- `content`：抓取内容分析，保存到 `content_analysis.json`。
- `batch`：读取 `my_notes.json`，批量抓取每篇笔记的详情与统计，合并保存。

### 5. 输出规范
- 所有结果必须写入 UTF-8 JSON 文件。
- Windows 控制台只打印简短进度，不打印中文详情，避免 GBK 编码错误。

### 6. 测试顺序建议
1. 单篇公开详情 + 评论（用 `681b8e04000000000303aefa` 测试）。
2. 单篇笔记统计（用同一 note_id 测试）。
3. 账号概览 + 内容分析。
4. 批量跑全部 108 篇笔记。

## 已知问题
- 控制台为 GBK，直接 print 中文会乱码或报错；已通过写文件规避。
- 创作者中心页面元素类名可能变化，点击操作优先使用文本定位或稳定 URL。
