# xhs-tool

自己写的小红书数据工具,不依赖 MCP.

用 Playwright 操控系统里的 Google Chrome,访问小红书创作者中心,拦截 API 获取自己账号的帖子数据(含浏览量 viewCount).

## 功能

- 扫码登录小红书创作者中心,保存 cookies
- 获取自己发布的笔记列表
- 每篇笔记包含:标题、发布时间、点赞、收藏、评论、转发、**浏览量(viewCount)**、图片、xsecToken 等

## 安装

```bash
cd xhs-tool
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

不需要额外装浏览器,脚本会自动使用你系统里的 Google Chrome.

## 使用

### 1. 登录(只需一次)

```bash
..\.venv\Scripts\python.exe main.py login --headful
```

会弹出一个 Chrome 窗口,扫码登录. 登录成功后 cookies 自动保存到 `cookies.json`.

### 2. 获取已发布笔记

```bash
..\.venv\Scripts\python.exe main.py notes --headful --limit 100 --output my_notes.json
```

参数:
- `--headful`: 显示浏览器窗口(首次建议用,方便观察)
- `--limit 100`: 最多获取 100 条
- `--output my_notes.json`: 结果保存到文件

输出文件是 UTF-8 编码的 JSON,可以直接用 Python 读取:

```python
import json
with open("my_notes.json", "r", encoding="utf-8") as f:
    notes = json.load(f)

for note in notes:
    print(note["title"], note["viewCount"])
```

### 3. 探索 API(可选)

如果你想自己找其他 API:

```bash
..\.venv\Scripts\python.exe main.py explore --headful --wait 60
```

## 数据字段说明

```json
{
  "id": "笔记ID",
  "type": "normal|video",
  "title": "标题",
  "time": "发布时间",
  "images": ["图片URL"],
  "likes": 点赞数,
  "collectedCount": 收藏数,
  "commentsCount": 评论数,
  "sharedCount": 转发数,
  "viewCount": 浏览量,
  "sticky": 是否置顶,
  "xsecToken": "详情/评论需要的 token"
}
```

## 技术原理

参考 xhs-mcp 的实现:

- 打开创作者中心笔记管理页: `https://creator.xiaohongshu.com/new/note-manager?source=official`
- 监听 API: `https://creator.xiaohongshu.com/api/galaxy/v2/creator/note/user/posted`
- 滚动页面触发懒加载,直到没有更多数据
- 解析响应中的 `data.notes` 数组

## 文件说明

| 文件 | 作用 |
|---|---|
| `auth.py` | 登录、保存/恢复 cookies |
| `api.py` | 调用/拦截小红书 API |
| `main.py` | 命令行入口 |
| `config.py` | 配置 |
| `cookies.json` | 登录状态(不提交 git) |
| `my_notes.json` | 获取到的笔记数据 |
