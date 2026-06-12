"""基于本地数据生成汇总报告."""
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import config


def _read_json(path: Path) -> Optional[Any]:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _ts_to_date(ts: int) -> str:
    if not ts:
        return ""
    try:
        return datetime.fromtimestamp(ts / 1000).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return ""


def _safe_get(data: Dict, *keys, default=0):
    for key in keys:
        if isinstance(data, dict) and key in data:
            data = data[key]
        else:
            return default
    return data


def build_report(top_n: int = 10, latest_n: int = 10) -> Dict[str, Any]:
    """读取本地所有数据,构建报告结构."""
    report = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_notes": 0,
        "latest_notes": [],
        "top_notes_by_views": [],
        "account_summary": {},
        "fans_summary": {},
        "trend_status": {"available": 0, "missing": 0, "missing_notes": []},
    }

    # 笔记列表
    notes = _read_json(config.DATA_DIR / "raw" / "notes" / "my_notes.json") or []
    report["total_notes"] = len(notes)

    # 按浏览量排序
    sorted_by_views = sorted(
        [n for n in notes if isinstance(n, dict)],
        key=lambda x: x.get("viewCount", 0),
        reverse=True
    )
    report["top_notes_by_views"] = sorted_by_views[:top_n]

    # 最新发布
    sorted_by_time = sorted(
        [n for n in notes if isinstance(n, dict) and n.get("time")],
        key=lambda x: x.get("time", ""),
        reverse=True
    )
    report["latest_notes"] = sorted_by_time[:latest_n]

    # 账号概览
    account = _read_json(config.DATA_DIR / "raw" / "account" / "account_overview.json") or {}
    seven = account.get("seven", {})
    report["account_summary"] = {
        "view_count_7d": seven.get("view_count", 0),
        "impl_count_7d": seven.get("impl_count", 0),
        "cover_click_rate": seven.get("cover_click_rate", 0),
        "like_count_7d": seven.get("like_count", 0),
        "collect_count_7d": seven.get("collect_count", 0),
        "comment_count_7d": seven.get("comment_count", 0),
        "share_count_7d": seven.get("share_count", 0),
        "rise_fans_count_7d": seven.get("rise_fans_count", 0),
        "publish_note_num_7d": seven.get("publish_note_num", 0),
    }

    # 粉丝数据
    fans = _read_json(config.DATA_DIR / "raw" / "fans" / "fans_data.json") or {}
    fans_seven = fans.get("seven", {})
    report["fans_summary"] = {
        "fans_count": fans_seven.get("fans_count", 0),
        "rise_fans_count_7d": fans_seven.get("rise_fans_count", 0),
        "leave_fans_count_7d": fans_seven.get("leave_fans_count", 0),
    }

    # trend 数据状态
    trends_dir = config.DATA_DIR / "raw" / "notes" / "trends"
    available_trend_ids = set()
    if trends_dir.exists():
        for f in trends_dir.glob("note_trend_*.json"):
            data = _read_json(f)
            note_id = _safe_get(data, "note_id", default="")
            trend_data = _safe_get(data, "data", default={})
            if note_id and not trend_data.get("no_data", True):
                available_trend_ids.add(note_id)

    note_ids = {n.get("id") for n in notes if isinstance(n, dict)}
    missing_ids = note_ids - available_trend_ids
    report["trend_status"]["available"] = len(available_trend_ids)
    report["trend_status"]["missing"] = len(missing_ids)
    report["trend_status"]["missing_notes"] = [
        {"id": nid, "title": next((n.get("title", "") for n in notes if n.get("id") == nid), "")}
        for nid in list(missing_ids)[:50]
    ]

    return report


def to_markdown(report: Dict[str, Any]) -> str:
    """生成 Markdown 报告."""
    lines = []
    lines.append("# xhs-analytics 数据报告\n")
    lines.append(f"生成时间：{report['generated_at']}\n")

    # 账号概览
    lines.append("## 📊 账号概览（近 7 日）\n")
    acc = report["account_summary"]
    lines.append(f"- 浏览量：**{acc.get('view_count_7d', 0):,}**")
    lines.append(f"- 曝光量：**{acc.get('impl_count_7d', 0):,}**")
    lines.append(f"- 封面点击率：**{acc.get('cover_click_rate', 0)}%**")
    lines.append(f"- 点赞：**{acc.get('like_count_7d', 0)}** | 收藏：**{acc.get('collect_count_7d', 0)}** | 评论：**{acc.get('comment_count_7d', 0)}** | 分享：**{acc.get('share_count_7d', 0)}**")
    lines.append(f"- 涨粉：**{acc.get('rise_fans_count_7d', 0)}** | 发布笔记：**{acc.get('publish_note_num_7d', 0)}**\n")

    # 粉丝
    lines.append("## 👥 粉丝数据\n")
    fans = report["fans_summary"]
    lines.append(f"- 粉丝总数：**{fans.get('fans_count', 0):,}**")
    lines.append(f"- 7 日新增：**{fans.get('rise_fans_count_7d', 0)}** | 7 日流失：**{fans.get('leave_fans_count_7d', 0)}**\n")

    # 笔记统计
    lines.append(f"## 📝 笔记统计\n")
    lines.append(f"总笔记数：**{report['total_notes']}**\n")

    lines.append("### 🔥 浏览量 Top 10\n")
    lines.append("| 排名 | 标题 | 浏览量 | 点赞 | 收藏 | 评论 | 时间 |")
    lines.append("|------|------|--------|------|------|------|------|")
    for idx, note in enumerate(report["top_notes_by_views"], 1):
        title = note.get("title", "")[:30]
        lines.append(f"| {idx} | {title} | {note.get('viewCount', 0):,} | {note.get('likes', 0)} | {note.get('collectedCount', 0)} | {note.get('commentsCount', 0)} | {note.get('time', '')} |")
    lines.append("")

    lines.append("### 🕒 最新发布\n")
    lines.append("| 标题 | 浏览量 | 点赞 | 时间 |")
    lines.append("|------|--------|------|------|")
    for note in report["latest_notes"]:
        title = note.get("title", "")[:35]
        lines.append(f"| {title} | {note.get('viewCount', 0):,} | {note.get('likes', 0)} | {note.get('time', '')} |")
    lines.append("")

    # trend 状态
    lines.append("## 🌊 Trend 数据状态\n")
    ts = report["trend_status"]
    lines.append(f"- 已获取趋势数据：**{ts['available']}** 篇")
    lines.append(f"- 暂无趋势数据：**{ts['missing']}** 篇\n")
    if ts["missing_notes"]:
        lines.append("### 暂无 trend 数据的笔记（前 50 篇）\n")
        lines.append("| 笔记 ID | 标题 |")
        lines.append("|---------|------|")
        for item in ts["missing_notes"]:
            lines.append(f"| {item['id']} | {item['title'][:35]} |")
        lines.append("")

    lines.append("---\n")
    lines.append("> 报告由 xhs-analytics 自动生成\n")
    return "\n".join(lines)


def to_html(report: Dict[str, Any]) -> str:
    """生成简单 HTML 报告."""
    md = to_markdown(report)
    # 极简转换：把 markdown 表格转成 HTML
    html_lines = []
    in_table = False
    rows = []

    for line in md.split("\n"):
        if line.startswith("| ") and line.endswith(" |"):
            if not in_table:
                in_table = True
                rows = []
            cells = [c.strip() for c in line.strip("|").split("|")]
            rows.append(cells)
        else:
            if in_table:
                # 渲染表格
                html_lines.append("<table border='1' cellpadding='8' cellspacing='0' style='border-collapse:collapse; width:100%;'>")
                for i, row in enumerate(rows):
                    tag = "th" if i == 0 else "td"
                    html_lines.append("<tr>")
                    for cell in row:
                        if i == 1 and all(c in "-:| " for c in cell):
                            continue
                        html_lines.append(f"<{tag}>{cell}</{tag}>")
                    html_lines.append("</tr>")
                html_lines.append("</table>")
                in_table = False
                rows = []
            if line.startswith("# "):
                html_lines.append(f"<h1>{line[2:]}</h1>")
            elif line.startswith("## "):
                html_lines.append(f"<h2>{line[3:]}</h2>")
            elif line.startswith("### "):
                html_lines.append(f"<h3>{line[4:]}</h3>")
            elif line.startswith("- "):
                html_lines.append(f"<li>{line[2:]}</li>")
            elif line.startswith("> "):
                html_lines.append(f"<blockquote>{line[2:]}</blockquote>")
            elif line.strip():
                html_lines.append(f"<p>{line}</p>")
            else:
                html_lines.append("<br>")

    if in_table:
        html_lines.append("<table border='1' cellpadding='8' cellspacing='0' style='border-collapse:collapse; width:100%;'>")
        for i, row in enumerate(rows):
            tag = "th" if i == 0 else "td"
            html_lines.append("<tr>")
            for cell in row:
                if i == 1 and all(c in "-:| " for c in cell):
                    continue
                html_lines.append(f"<{tag}>{cell}</{tag}>")
            html_lines.append("</tr>")
        html_lines.append("</table>")

    body = "\n".join(html_lines)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>xhs-analytics 数据报告</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; max-width: 960px; margin: 40px auto; padding: 0 20px; color: #333; line-height: 1.6; }}
h1 {{ color: #ff2442; }}
h2 {{ color: #333; border-bottom: 2px solid #eee; padding-bottom: 8px; }}
h3 {{ color: #555; }}
table {{ margin: 16px 0; font-size: 14px; }}
th {{ background: #f5f5f5; text-align: left; }}
td, th {{ border: 1px solid #ddd; padding: 8px; }}
blockquote {{ color: #888; font-style: italic; }}
</style>
</head>
<body>
{body}
</body>
</html>
"""


def save_report(report_dir: Optional[Path] = None, top_n: int = 10, latest_n: int = 10) -> Dict[str, str]:
    """生成并保存 Markdown 和 HTML 报告."""
    report_dir = report_dir or (config.DATA_DIR / "reports")
    report_dir.mkdir(parents=True, exist_ok=True)

    report = build_report(top_n=top_n, latest_n=latest_n)
    md = to_markdown(report)
    html = to_html(report)

    md_path = report_dir / "summary_report.md"
    html_path = report_dir / "summary_report.html"

    md_path.write_text(md, encoding="utf-8")
    html_path.write_text(html, encoding="utf-8")

    return {
        "markdown": str(md_path),
        "html": str(html_path),
    }
