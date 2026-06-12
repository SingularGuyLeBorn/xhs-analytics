# xhs-analytics 可获取数据字段全览

> 以下字段均基于实际抓取结果整理，来自 `data/` 目录下的真实 JSON 文件。

---

## 1. 笔记列表 `data/raw/notes/my_notes.json`

来源 API：`/api/galaxy/v2/creator/note/user/posted`

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| `id` | string | 笔记唯一 ID | `681b8e04000000000303aefa` |
| `type` | string | 笔记类型：`normal` 图文 / `video` 视频 | `normal` |
| `title` | string | 笔记标题 | `动手做『多模态RAG』（一）初步实践` |
| `time` | string | 发布时间（北京时间） | `2025-05-08 00:44` |
| `images` | array | 图片 URL 列表 | `["http://sns-na-i1.xhscdn.com/..."]` |
| `likes` | int | 点赞数 | `648` |
| `collectedCount` | int | 收藏数 | `1019` |
| `commentsCount` | int | 评论数 | `64` |
| `sharedCount` | int | 转发/分享数 | `162` |
| `viewCount` | int | **浏览量** | `10592` |
| `sticky` | bool | 是否置顶 | `true` / `false` |
| `level` | int | 笔记等级/状态码 | `0` |
| `permissionCode` | int | 权限码：`0` 公开 | `0` |
| `permissionMsg` | string | 权限说明 | `""` |
| `schedulePostTime` | int | 定时发布时间戳（毫秒），未定时为 0 | `0` |
| `xsecToken` | string | 访问公开详情/评论需要的 token | `YBWc5eVxXTtfVT...` |

---

## 2. 账号概览 `data/raw/account/account_overview.json`

来源 API：`/api/galaxy/v2/creator/datacenter/account/base`

数据分 `seven`（近 7 日）和 `thirty`（近 30 日）两个对象，字段结构相同。

### 汇总指标

| 字段 | 类型 | 说明 |
|------|------|------|
| `view_count` | int | 总浏览量 |
| `impl_count` | int | 总曝光量（ impressions ） |
| `cover_click_rate` | float | 封面点击率（%） |
| `like_count` | int | 总点赞数 |
| `collect_count` | int | 总收藏数 |
| `comment_count` | int | 总评论数 |
| `share_count` | int | 总分享数 |
| `rise_fans_count` | int | 涨粉数 |
| `loss_fans_count` | int | 掉粉数 |
| `net_rise_fans_count` | int | 净增粉 |
| `publish_note_num` | int | 发布笔记数 |
| `publish_normal_note_num` | int | 发布图文笔记数 |
| `publish_video_note_num` | int | 发布视频笔记数 |
| `avg_view_time` | float | 平均观看时长（秒） |
| `view_time_avg` | int | 总观看时长（秒） |
| `home_view_count` | int | 主页访问量 |
| `home_conversion_rise_fans_rate` | float | 主页转粉率（%） |
| `danmaku_count` | int | 弹幕数（视频） |
| `video_full_view_rate` | float | 视频完播率（%） |

### 趋势数组（每日一个数据点）

每个元素格式：`{date: 时间戳(ms), count: 数值, count_with_double: 数值}`

| 字段 | 说明 |
|------|------|
| `view_list` | 每日浏览量 |
| `impl_count_list` | 每日曝光量 |
| `cover_click_rate_list` | 每日封面点击率 |
| `like_list` | 每日点赞数 |
| `collect_list` | 每日收藏数 |
| `comment_list` | 每日评论数 |
| `share_list` | 每日分享数 |
| `rise_fans_list` | 每日涨粉数 |
| `loss_fans_count_list` | 每日掉粉数 |
| `net_rise_fans_count_list` | 每日净增粉 |
| `avg_view_time_list` | 每日平均观看时长 |
| `view_time_list` | 每日总观看时长 |
| `publish_note_num_list` | 每日发布笔记数 |
| `home_view_list` | 每日主页访问量 |
| `home_conversion_rise_fans_rate_list` | 每日主页转粉率 |
| `danmaku_list` | 每日弹幕数 |
| `video_full_view_rate_list` | 每日视频完播率 |

---

## 3. 内容分析 `data/raw/content/content_analysis.json`

来源 API：`/api/galaxy/creator/datacenter/note/analyze/list`

返回最近发布的笔记列表（默认 10 条，可翻页），每篇笔记字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | 笔记 ID |
| `title` | string | 标题 |
| `type` | int | 类型：`1` 图文 |
| `post_time` | int | 发布时间戳（毫秒） |
| `update_time` | int | 更新时间戳 |
| `user_update_time` | int | 用户编辑时间 |
| `read_count` | int | **阅读量** |
| `imp_count` | int | **曝光量** |
| `coverClickRate` | float | **封面点击率** |
| `view_time_avg` | int | 平均观看时长（秒） |
| `like_count` | int | 点赞数 |
| `fav_count` | int | 收藏数 |
| `comment_count` | int | 评论数 |
| `share_count` | int | 分享数 |
| `increase_fans_count` | int | 该笔记带来的涨粉数 |
| `danmaku_count` | int | 弹幕数 |
| `audit_status` | int | 审核状态 |
| `cover_url` | string | 封面图 URL |

---

## 4. 单篇笔记统计 `data/raw/notes/stats/note_stats_<id>.json`

来源 API：`/api/galaxy/creator/datacenter/note/base`

### 汇总指标

| 字段 | 说明 |
|------|------|
| `view_count` | 浏览量 |
| `like_count` | 点赞数 |
| `collect_count` | 收藏数 |
| `comment_count` | 评论数 |
| `share_count` | 分享数 |
| `danmaku_count` | 弹幕数 |
| `impl_count` | 曝光量（部分笔记可能为 `-1`） |
| `cover_click_rate` | 封面点击率（部分笔记可能为 `-1`） |
| `view_time_avg` | 平均观看时长（部分笔记可能为 `-1`） |
| `full_view_rate` | 完播率（视频） |
| `finish5s_rate` | 5 秒完播率 |
| `exit_view2s_rate` | 2 秒跳出率 |
| `avg_view_image` | 平均阅读图片数 |
| `note_post_days` | 笔记已发布天数 |
| `rise_fans_count` | 该笔记带来的涨粉数 |

### `note_info` 笔记信息

| 字段 | 说明 |
|------|------|
| `id` | 笔记 ID |
| `type` | `NORMAL` / `VIDEO` |
| `desc` | 正文描述 |
| `post_time` | 发布时间戳 |
| `update_time` | 更新时间戳 |
| `user_update_time` | 用户编辑时间 |
| `view_count` | 浏览量 |
| `like_count` | 点赞数 |
| `comment_count` | 评论数 |
| `cover_url` | 封面 URL |
| `tags` | 话题标签数组：`[{id, type, name}]` |
| `labels` | 标签数组 |
| `good_names` | 商品标签 |
| `audit_status` | 审核状态 |

### `hour` 小时级曲线

每个字段都是数组，元素格式：`{date: 时间戳(ms), count: 数值, count_with_double: 数值}`

| 字段 | 说明 |
|------|------|
| `view_list` | 每小时浏览量 |
| `like_list` | 每小时点赞数 |
| `collect_list` | 每小时收藏数 |
| `share_list` | 每小时分享数 |
| `comment_list` | 每小时评论数 |
| `view_time_list` | 每小时观看时长 |
| `avg_view_image_list` | 每小时平均阅读图片数 |
| `cover_click_rate_list` | 每小时封面点击率 |
| `finish5s_list` | 每小时 5 秒完播率 |
| `finish_list` | 每小时完播率 |
| `exit_view2s_list` | 每小时 2 秒跳出率 |
| `danmaku_list` | 每小时弹幕数 |
| `imp_list` | 每小时曝光量 |
| `rise_fans_list` | 每小时涨粉数 |

> ⚠️ 小时级数据只对**较新的笔记**有效，发布较久的笔记返回空数组。

---

## 5. 粉丝数据 `data/raw/fans/fans_data.json`

来源 API：`/api/galaxy/creator/data/fans/overall_new`

数据分 `seven`（近 7 日）和 `thirty`（近 30 日）。

| 字段 | 说明 |
|------|------|
| `fans_count` | 当前粉丝总数 |
| `rise_fans_count` | 新增粉丝数 |
| `leave_fans_count` | 流失粉丝数 |
| `fans_list` | 每日粉丝总数趋势 |
| `rise_fans_list` | 每日新增粉丝趋势 |
| `leave_fans_list` | 每日流失粉丝趋势 |

---

## 6. 单篇笔记受众趋势 `data/raw/notes/trends/note_trend_<id>.json`

来源 API：`/api/galaxy/creator/datacenter/note/analyze/audience/trend`

| 字段 | 说明 |
|------|------|
| `trend_list` | 趋势数据（阅读/互动曲线） |
| `danmaku_list` | 弹幕趋势 |
| `images_list` | 笔记图片列表 |
| `no_data` | 是否有数据：`false` 表示有数据 |
| `no_data_tip_msg` | 无数据提示 |

> ⚠️ 实测部分笔记返回 `no_data: true`，说明该接口数据可能还在统计中或未对全部笔记开放。

---

## 7. 批量状态文件

### `data/processed/notes/batch_note_stats.json`

每篇笔记的结构：
```json
{
  "id": "笔记ID",
  "title": "标题",
  "statistics": { /* 单篇统计完整数据 */ }
}
```

### `data/processed/notes/batch_trend_status.json`

每篇笔记的结构：
```json
{
  "id": "笔记ID",
  "title": "标题",
  "has_data": true / false
}
```

---

## 总结：核心数据获取能力

| 数据维度 | 是否可获取 | 详细程度 |
|---------|-----------|---------|
| 发布时间 | ✅ | 精确到分钟 |
| 浏览量（viewCount） | ✅ | 单篇 + 账号汇总 |
| 曝光量（impl_count） | ✅ | 单篇 + 账号每日趋势 |
| 阅读量（read_count） | ✅ | 单篇 |
| 点赞数 | ✅ | 单篇 + 账号每日趋势 |
| 收藏数 | ✅ | 单篇 + 账号每日趋势 |
| 评论数 | ✅ | 单篇 + 账号每日趋势 |
| 分享/转发数 | ✅ | 单篇 + 账号每日趋势 |
| 封面点击率 | ✅ | 单篇 + 账号每日趋势 |
| 平均观看时长 | ✅ | 单篇 + 账号每日 |
| 完播率 | ✅ | 单篇（视频） |
| 粉丝总数/增减 | ✅ | 当前 + 7 日/30 日趋势 |
| 单篇小时级曲线 | ✅ | 新笔记有效 |
| 单篇长期趋势 | ⚠️ | 接口已通，部分笔记暂无数据 |
| 评论内容/公开详情 | ❌ | 创作者中心 cookies 对 www 端不生效 |
