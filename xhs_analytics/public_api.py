import json
import re
import time
import urllib.parse
from typing import Any, Dict, List, Optional

import requests
from playwright.sync_api import sync_playwright

from . import config


DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
)


def _extract_initial_state(html: str) -> Optional[Dict[str, Any]]:
    """
    从小红书 explore 页面 HTML 中解析 window.__INITIAL_STATE__.
    返回解析后的 dict,失败返回 None.
    """
    marker = "window.__INITIAL_STATE__="
    start = html.find(marker)
    if start == -1:
        return None

    # 找到包含该赋值的 <script> 结束标签
    script_start = html.rfind("<script", 0, start)
    script_end = html.find("</script>", start)
    if script_start == -1 or script_end == -1:
        return None

    script = html[script_start:script_end]
    assign_start = script.find(marker) + len(marker)
    json_str = script[assign_start:]

    # 小红书偶尔会在 JSON 里写 undefined,需要替换成 null
    json_str = re.sub(r":\s*undefined\s*([,}\]])", r":null\1", json_str)

    try:
        return json.loads(json_str)
    except json.JSONDecodeError as e:
        print(f"[public] 解析 __INITIAL_STATE__ 失败: {e}")
        return None


def _load_www_cookies() -> Dict[str, str]:
    """加载本地保存的 www 端 cookies,返回 requests 可用的 dict."""
    if not config.WWW_COOKIES_FILE.exists():
        return {}
    try:
        cookies = json.loads(config.WWW_COOKIES_FILE.read_text(encoding="utf-8"))
        return {c["name"]: c["value"] for c in cookies}
    except Exception as e:
        print(f"[public] 加载 www cookies 失败: {e}")
        return {}


def fetch_note_basic(note_id: str, xsec_token: str) -> Dict[str, Any]:
    """
    抓取小红书公开 explore 页面,解析笔记基础信息(标题、正文、互动数等).
    不需要登录.
    """
    # 避免对已经 URL-encoded 的 token 二次编码
    token = urllib.parse.unquote(xsec_token)
    url = (
        f"https://www.xiaohongshu.com/explore/{note_id}"
        f"?xsec_token={urllib.parse.quote(token)}"
        f"&xsec_source=pc_creatormng"
    )
    headers = {
        "User-Agent": DEFAULT_USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }

    try:
        r = requests.get(url, headers=headers, timeout=20)
        r.raise_for_status()
    except Exception as e:
        return {"success": False, "error": f"请求页面失败: {e}"}

    state = _extract_initial_state(r.text)
    if not state:
        return {"success": False, "error": "无法解析页面初始状态"}

    note_detail_map = state.get("note", {}).get("noteDetailMap", {})
    if note_id not in note_detail_map:
        return {"success": False, "error": "页面未返回该笔记数据"}

    raw = note_detail_map[note_id]
    note = raw.get("note", {})
    interact = note.get("interactInfo", {})

    return {
        "success": True,
        "note_id": note_id,
        "title": note.get("title", ""),
        "desc": note.get("desc", ""),
        "type": note.get("type", ""),
        "time": note.get("time", 0),
        "user": {
            "user_id": note.get("user", {}).get("userId", ""),
            "nickname": note.get("user", {}).get("nickname", ""),
            "avatar": note.get("user", {}).get("avatar", ""),
        },
        "images": [_image_url(img) for img in note.get("imageList", [])],
        "tags": [tag.get("name", "") for tag in note.get("tagList", [])],
        "counts": {
            "liked": _int_or_str(interact.get("likedCount")),
            "collected": _int_or_str(interact.get("collectedCount")),
            "comment": _int_or_str(interact.get("commentCount")),
            "shared": _int_or_str(interact.get("shareCount")),
        },
        "raw": raw,
    }


def _int_or_str(value: Any) -> int:
    """把可能是 str/int 的计数转成 int."""
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.isdigit():
        return int(value)
    return 0


def _image_url(img: Dict[str, Any]) -> str:
    """从 imageList 元素中提取可用的图片 URL."""
    if not isinstance(img, dict):
        return ""
    if img.get("urlDefault"):
        return img["urlDefault"]
    if img.get("url"):
        return img["url"]
    info_list = img.get("infoList", [])
    for info in info_list:
        if isinstance(info, dict) and info.get("imageScene") == "WB_DFT" and info.get("url"):
            return info["url"]
    for info in info_list:
        if isinstance(info, dict) and info.get("url"):
            return info["url"]
    return ""


def fetch_comments(
    note_id: str,
    xsec_token: str,
    max_comments: int = 20,
    cookies: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """
    抓取 top 评论.
    先尝试直接请求 edith 评论接口;若被风控,则回退到 Playwright 渲染页面后从 __INITIAL_STATE__ 读取.
    需要 www 端登录 cookies.
    """
    cookies = cookies or _load_www_cookies()
    if not cookies:
        return {"success": False, "error": "未找到 www 端登录 cookies,请先运行 login-www"}

    # 先尝试 requests 快速路径
    result = _fetch_comments_via_requests(note_id, xsec_token, max_comments, cookies)
    if result.get("success"):
        return result

    print(f"[public] requests 抓评论失败({result.get('error')}),回退到 Playwright...")
    return _fetch_comments_via_playwright(note_id, xsec_token, max_comments)


def _fetch_comments_via_requests(
    note_id: str,
    xsec_token: str,
    max_comments: int,
    cookies: Dict[str, str],
) -> Dict[str, Any]:
    """直接请求 edith 评论接口."""
    base_url = "https://edith.xiaohongshu.com/api/sns/web/v2/comment/page"
    headers = {
        "User-Agent": DEFAULT_USER_AGENT,
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Referer": f"https://www.xiaohongshu.com/explore/{note_id}?xsec_token={urllib.parse.quote(xsec_token)}&xsec_source=pc_creatormng",
        "Origin": "https://www.xiaohongshu.com",
    }

    all_comments: List[Dict[str, Any]] = []
    cursor = ""
    pages = 0
    max_pages = 10

    while len(all_comments) < max_comments and pages < max_pages:
        params = {
            "note_id": note_id,
            "cursor": cursor,
            "top_comment_id": "",
            "image_formats": "jpg,webp,avif",
            "xsec_token": urllib.parse.unquote(xsec_token),
        }
        try:
            r = requests.get(base_url, params=params, headers=headers, cookies=cookies, timeout=20)
            r.raise_for_status()
            data = r.json()
        except Exception as e:
            return {"success": False, "error": f"请求评论接口失败: {e}"}

        if data.get("code") != 0:
            return {
                "success": False,
                "error": f"接口返回错误: {data.get('msg', data.get('code'))}",
                "code": data.get("code"),
            }

        comments = data.get("data", {}).get("comments", [])
        if not comments:
            break

        for c in comments:
            all_comments.append(_normalize_comment(c))
            if len(all_comments) >= max_comments:
                break

        cursor = data.get("data", {}).get("cursor", "")
        if not cursor:
            break
        pages += 1
        time.sleep(0.5)

    all_comments.sort(key=lambda x: x.get("like_count", 0), reverse=True)
    all_comments = all_comments[:max_comments]

    return {
        "success": True,
        "note_id": note_id,
        "count": len(all_comments),
        "comments": all_comments,
    }


def _fetch_comments_via_playwright(
    note_id: str,
    xsec_token: str,
    max_comments: int,
) -> Dict[str, Any]:
    """通过 Playwright 渲染 explore 页面,从 __INITIAL_STATE__ 读取评论."""
    if not config.WWW_COOKIES_FILE.exists():
        return {"success": False, "error": "未找到 www cookies,请先运行 login-www"}

    cookies = json.loads(config.WWW_COOKIES_FILE.read_text(encoding="utf-8"))
    token = urllib.parse.unquote(xsec_token)
    url = (
        f"https://www.xiaohongshu.com/explore/{note_id}"
        f"?xsec_token={urllib.parse.quote(token)}"
        f"&xsec_source=pc_creatormng"
    )

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            channel="chrome",
            args=["--disable-blink-features=AutomationControlled"]
        )
        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent=DEFAULT_USER_AGENT,
            locale="zh-CN",
        )
        context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)
        context.add_cookies(cookies)
        page = context.new_page()

        try:
            # domcontentloaded 比 networkidle 更稳定,避免长时间等待
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            # 再等一会儿让评论 API 完成
            time.sleep(4)

            # 从 __INITIAL_STATE__ 读取评论
            state = page.evaluate('''(noteId) => {
                const s = window.__INITIAL_STATE__;
                if (!s || !s.note || !s.note.noteDetailMap) return null;
                const nd = s.note.noteDetailMap[noteId];
                if (!nd || !nd.comments || !nd.comments.list) return null;
                return nd.comments.list;
            }''', note_id)

            if not state:
                return {"success": False, "error": "Playwright 未读取到评论数据"}

            comments = [_normalize_comment(c) for c in state[:max_comments]]
            comments.sort(key=lambda x: x.get("like_count", 0), reverse=True)
            comments = comments[:max_comments]

            return {
                "success": True,
                "note_id": note_id,
                "count": len(comments),
                "comments": comments,
            }
        except Exception as e:
            return {"success": False, "error": f"Playwright 抓取评论失败: {e}"}
        finally:
            browser.close()


def _normalize_comment(c: Dict[str, Any]) -> Dict[str, Any]:
    """把 edith 评论接口/页面初始状态返回的字段规范化."""
    user = c.get("user_info", {}) or c.get("userInfo", {}) or {}
    like_count = c.get("like_count") or c.get("likeCount") or 0
    sub_count = c.get("sub_comment_count") or c.get("subCommentCount") or 0
    return {
        "id": c.get("id", ""),
        "content": c.get("content", ""),
        "like_count": _int_or_str(like_count),
        "sub_comment_count": _int_or_str(sub_count),
        "create_time": c.get("create_time", 0),
        "user": {
            "user_id": user.get("user_id", ""),
            "nickname": user.get("nickname", ""),
            "avatar": user.get("image", user.get("avatar", "")),
        },
        "sub_comments": [_normalize_comment(sc) for sc in c.get("sub_comments", [])[:3]],
    }


def fetch_note_detail(
    note_id: str,
    xsec_token: str,
    max_comments: int = 20,
) -> Dict[str, Any]:
    """
    抓取单篇笔记的完整公开信息:基础信息 + top 评论.
    评论需要 www 端登录 cookies.
    """
    basic = fetch_note_basic(note_id, xsec_token)
    if not basic.get("success"):
        return basic

    comments = fetch_comments(note_id, xsec_token, max_comments=max_comments)
    if not comments.get("success"):
        # 评论失败不阻断基础信息,但把错误带回去
        basic["comments_error"] = comments.get("error")
        basic["comments"] = []
        return basic

    basic["comments"] = comments["comments"]
    basic["comments_fetched"] = comments["count"]
    return basic


def fetch_creator_view_count(note_id: str) -> Optional[int]:
    """
    通过创作者中心获取单篇笔记的浏览量.
    需要创作者中心登录 cookies,失败返回 None.
    """
    try:
        from .api import xhs_session, XhsApi
        with xhs_session(headless=True) as session:
            api = XhsApi(session.page)
            stats = api.get_note_statistics(note_id)
            if stats.get("success"):
                view_count = stats.get("data", {}).get("view_count")
                if isinstance(view_count, int) and view_count >= 0:
                    return view_count
        return None
    except Exception as e:
        print(f"[public] 获取创作者中心浏览量失败: {e}")
        return None


def render_cheat_report(note_detail: Dict[str, Any], view_count: Optional[int] = None) -> str:
    """
    把 fetch_note_detail 的结果渲染成 cheat-on-content 期望的 report.md 格式.
    view_count 可从创作者中心统计补充;不提供则标注为未获取.
    """
    if not note_detail.get("success"):
        return f"# 数据抓取失败\n\n{note_detail.get('error', '')}\n"

    note_id = note_detail.get("note_id", "")
    title = note_detail.get("title", "")
    counts = note_detail.get("counts", {})
    comments = note_detail.get("comments", [])

    likes = counts.get("liked", 0)
    collects = counts.get("collected", 0)
    comments_count = counts.get("comment", 0)
    shares = counts.get("shared", 0)

    lines = [
        f"# {title}",
        "",
        f"- **笔记ID**: {note_id}",
        f"- **平台**: xhs",
        f"- **抓取时间**: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## 基础数据",
        "",
    ]

    if view_count:
        lines.append(f"- 浏览: {view_count}")
        if view_count > 0:
            lines.extend([
                f"- 点赞: {likes}（赞阅比 {likes / view_count * 100:.2f}%）",
                f"- 收藏: {collects}（藏阅比 {collects / view_count * 100:.2f}%）",
                f"- 评论: {comments_count}（评阅比 {comments_count / view_count * 100:.2f}%）",
                f"- 分享: {shares}（享阅比 {shares / view_count * 100:.2f}%）",
            ])
    else:
        lines.extend([
            "- 浏览: （公开页无浏览量,需从创作者中心统计补充）",
            f"- 点赞: {likes}",
            f"- 收藏: {collects}",
            f"- 评论: {comments_count}",
            f"- 分享: {shares}",
        ])

    lines.extend(["", "## Top 评论", ""])

    if not comments:
        lines.append("*未抓取到评论*")
    else:
        for idx, c in enumerate(comments, 1):
            nick = c.get("user", {}).get("nickname", "匿名")
            content = c.get("content", "")
            like_count = c.get("like_count", 0)
            lines.append(f"{idx}. **{nick}** ({like_count}赞): {content}")

    lines.extend(["", "## 正文", "", note_detail.get("desc", "") or "（无）"])
    return "\n".join(lines) + "\n"
