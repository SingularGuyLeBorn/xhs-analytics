import json
import time
from typing import List, Dict, Any, Optional
from contextlib import contextmanager

from playwright.sync_api import sync_playwright, Page, Response, Browser, BrowserContext

import config
from auth import load_cookies, load_local_storage, has_login_cookie


class XhsSession:
    """管理小红书浏览器会话的整个生命周期"""

    def __init__(self, headless: bool = config.HEADLESS, start_url: Optional[str] = None):
        self.headless = headless
        self.start_url = start_url or config.XHS_CREATOR_URL
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False

    def start(self):
        """启动浏览器并登录"""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            headless=self.headless,
            channel="chrome",
            args=["--disable-blink-features=AutomationControlled"]
        )
        self.context = self.browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        self.context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)

        self.page = self.context.new_page()

        # 加载 cookies
        load_cookies(self.context)

        print(f"[auth] 正在打开 {self.start_url}")
        self.page.goto(self.start_url, wait_until="domcontentloaded", timeout=60000)

        if has_login_cookie(self.context):
            print("[auth] cookies 有效,已恢复登录状态")
        else:
            print("[auth] cookies 失效或不存在,请扫码登录")
            print("[auth] 请在打开的浏览器窗口中完成登录,然后按回车继续...")
            try:
                input()
            except EOFError:
                # 非交互环境等待 120 秒
                time.sleep(120)

            self.page.reload(wait_until="networkidle", timeout=30000)
            if not has_login_cookie(self.context):
                raise RuntimeError("登录失败,未检测到登录态 cookie")

            from auth import save_cookies, save_local_storage
            save_cookies(self.context)
            save_local_storage(self.page)
            print("[auth] 登录态已保存")

    def close(self):
        """关闭浏览器"""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()


class XhsApi:
    def __init__(self, page: Page):
        self.page = page
        self.responses: List[Dict[str, Any]] = []

    def explore_apis(self, url: str = config.XHS_CREATOR_URL, wait_seconds: int = 30):
        """
        探索模式: 打开指定页面,打印所有小红书 API 请求的 URL 和响应.
        用于定位获取笔记列表/详情的真实 API.
        """
        print(f"[api] 正在打开 {url},会监听 {wait_seconds} 秒内的 API 请求...")
        self._listen_network()
        self.page.goto(url, wait_until="networkidle", timeout=60000)
        time.sleep(wait_seconds)

        print(f"[api] 共捕获 {len(self.responses)} 条相关请求:\n")
        for idx, resp in enumerate(self.responses, 1):
            print(f"--- [{idx}] {resp['status']} {resp['url']}")
            if isinstance(resp['data'], dict):
                summary = json.dumps(resp['data'], ensure_ascii=False)[:1000]
                print(summary)
            else:
                print(str(resp['data'])[:1000])
            print()

    def _listen_network(self):
        """监听创作者中心相关的 API 响应"""
        def handle_response(response: Response):
            url = response.url
            if "xiaohongshu.com/api/" in url or "creator.xiaohongshu.com" in url:
                try:
                    body = response.body()
                    text = body.decode("utf-8", errors="ignore")
                    try:
                        data = json.loads(text)
                    except json.JSONDecodeError:
                        data = text
                    self.responses.append({
                        "url": url,
                        "status": response.status,
                        "data": data
                    })
                except Exception:
                    pass

        self.page.on("response", handle_response)

    def get_user_notes(self, tab: int = 0, limit: int = 100, timeout: int = 60000) -> List[Dict[str, Any]]:
        """
        获取当前登录账号的已发布笔记列表(含浏览量).

        参考 xhs-mcp 实现:
        - 打开 https://creator.xiaohongshu.com/new/note-manager?source=official
        - 监听 /api/galaxy/v2/creator/note/user/posted API 响应
        - 滚动页面触发懒加载,直到没有更多或达到 limit

        返回字段:
        id, type, title, time, images, likes, collectedCount, commentsCount,
        sharedCount, viewCount(浏览量), sticky, level, permissionCode, xsecToken
        """
        NOTE_MANAGER_URL = "https://creator.xiaohongshu.com/new/note-manager?source=official"
        POSTED_NOTES_API = "https://creator.xiaohongshu.com/api/galaxy/v2/creator/note/user/posted"

        print(f"[api] 正在打开笔记管理页面: {NOTE_MANAGER_URL}")
        all_notes: List[Dict[str, Any]] = []
        last_page = -2
        request_count = 0
        start_time = time.time()
        last_response_time = time.time()

        def handle_response(response: Response):
            nonlocal last_page, request_count, last_response_time
            url = response.url
            if POSTED_NOTES_API in url:
                try:
                    data = response.json()
                    if data.get("success") and data.get("data", {}).get("notes"):
                        request_count += 1
                        last_page = data["data"].get("page", -2)
                        notes = self._parse_notes(data["data"]["notes"])
                        last_response_time = time.time()
                        print(f"[api] 收到第 {request_count} 批笔记,本批 {len(notes)} 条,累计 {len(all_notes) + len(notes)} 条, page={last_page}")
                        for note in notes:
                            if not any(n["id"] == note["id"] for n in all_notes):
                                all_notes.append(note)
                except Exception as e:
                    print(f"[api] 解析响应失败: {e}")

        self.page.on("response", handle_response)

        try:
            self.page.goto(NOTE_MANAGER_URL, wait_until="domcontentloaded", timeout=30000)
            try:
                self.page.wait_for_load_state("networkidle", timeout=30000)
            except Exception:
                pass
            time.sleep(2)

            # 等待首次 API 响应
            try:
                self.page.wait_for_response(
                    lambda r: POSTED_NOTES_API in r.url,
                    timeout=15000
                )
            except Exception:
                print("[api] 等待首次 API 响应超时,继续尝试滚动...")

            # 滚动加载更多
            no_new_response_count = 0
            max_no_new_response = 5  # 连续 5 次滚动没有新响应,认为到底了

            while (len(all_notes) < limit and
                   (time.time() - start_time) * 1000 < timeout):

                # 如果上次收到新响应后已经比较久,再滚动
                self._scroll_down(distance=800)
                time.sleep(1.5)

                # 检查这次滚动后有没有收到新响应
                if time.time() - last_response_time > 8:
                    no_new_response_count += 1
                    print(f"[api] 滚动后未检测到新响应 ({no_new_response_count}/{max_no_new_response})")
                    if no_new_response_count >= max_no_new_response:
                        print("[api] 连续多次无新响应,认为已加载全部")
                        break
                else:
                    no_new_response_count = 0

                # 到达最后一页
                if last_page == -1:
                    print("[api] 已到达最后一页")
                    break

            print(f"[api] 完成,共获取 {len(all_notes)} 条笔记")
            return all_notes[:limit]

        except Exception as e:
            print(f"[api] 获取笔记列表失败: {e}")
            return all_notes

    def _parse_notes(self, notes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """解析 API 返回的笔记数据"""
        return [{
            "id": note.get("id", ""),
            "type": note.get("type", "normal"),
            "title": note.get("display_title", ""),
            "time": note.get("time", ""),
            "images": [img.get("url", "") for img in note.get("images_list", [])],
            "likes": note.get("likes", 0),
            "collectedCount": note.get("collected_count", 0),
            "commentsCount": note.get("comments_count", 0),
            "sharedCount": note.get("shared_count", 0),
            "viewCount": note.get("view_count", 0),
            "sticky": note.get("sticky", False),
            "level": note.get("level", 0),
            "permissionCode": note.get("permission_code", 0),
            "permissionMsg": note.get("permission_msg", ""),
            "schedulePostTime": note.get("schedule_post_time", 0),
            "xsecToken": note.get("xsec_token", ""),
        } for note in notes]

    def _scroll_down(self, distance: int = 800):
        """向下滚动笔记列表容器"""
        self.page.evaluate("""
            (distance) => {
                // 小红书创作者中心笔记管理页的实际滚动容器
                const containers = [
                    document.querySelector('.content'),
                    document.querySelector('.note-list'),
                    document.querySelector('.content-container'),
                    document.querySelector('main'),
                    document.documentElement,
                ];
                for (const container of containers) {
                    if (container && container.scrollHeight > container.clientHeight) {
                        container.scrollBy(0, distance);
                        return;
                    }
                }
                window.scrollBy(0, distance);
            }
        """, distance)


@contextmanager
def xhs_session(headless: bool = config.HEADLESS, start_url: Optional[str] = None):
    """上下文管理器,自动管理会话生命周期"""
    session = XhsSession(headless=headless, start_url=start_url)
    try:
        session.start()
        yield session
    finally:
        session.close()


def main_explore():
    """入口: 先探索 API"""
    with xhs_session(headless=False) as session:
        api = XhsApi(session.page)
        api.explore_apis(config.XHS_CREATOR_URL, wait_seconds=60)


if __name__ == "__main__":
    main_explore()
