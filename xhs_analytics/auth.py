import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright, Page, BrowserContext

from . import config


class BrowserSession:
    """Hold Playwright lifecycle objects so callers can close everything cleanly."""

    def __init__(self, playwright, browser, context, page):
        self.playwright = playwright
        self.browser = browser
        self.context = context
        self.page = page

    def close(self):
        """Close browser and stop Playwright."""
        try:
            self.browser.close()
        except Exception:
            pass
        try:
            self.playwright.stop()
        except Exception:
            pass


def save_cookies(context: BrowserContext, path: Path = config.COOKIES_FILE):
    """保存 cookies 到文件"""
    cookies = context.cookies()
    path.write_text(json.dumps(cookies, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[auth] cookies 已保存到 {path}")


def load_cookies(context: BrowserContext, path: Path = config.COOKIES_FILE) -> bool:
    """从文件加载 cookies"""
    if not path.exists():
        return False
    try:
        cookies = json.loads(path.read_text(encoding="utf-8"))
        context.add_cookies(cookies)
        print(f"[auth] 已从 {path} 加载 cookies")
        return True
    except Exception as e:
        print(f"[auth] 加载 cookies 失败: {e}")
        return False


def save_local_storage(page: Page, path: Path = config.LOCAL_STORAGE_FILE):
    """保存 localStorage,小红书有些 token 存在这里"""
    try:
        data = page.evaluate("() => JSON.stringify(localStorage)")
        path.write_text(data, encoding="utf-8")
        print(f"[auth] localStorage 已保存到 {path}")
    except Exception as e:
        print(f"[auth] 保存 localStorage 失败: {e}")


def load_local_storage(page: Page, path: Path = config.LOCAL_STORAGE_FILE) -> bool:
    """恢复 localStorage"""
    if not path.exists():
        return False
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        for key, value in data.items():
            page.evaluate("([k, v]) => localStorage.setItem(k, v)", [key, value])
        print(f"[auth] 已从 {path} 恢复 localStorage")
        return True
    except Exception as e:
        print(f"[auth] 恢复 localStorage 失败: {e}")
        return False


def has_login_cookie(context: BrowserContext) -> bool:
    """检查 cookies 中是否有小红书创作者中心登录态"""
    try:
        cookies = context.cookies()
        names = {c.get("name", "") for c in cookies}
        # 创作者中心登录态的真实标记
        login_markers = {
            "access-token-creator.xiaohongshu.com",
            "galaxy_creator_session_id",
            "customer-sso-sid",
            "x-user-id-creator.xiaohongshu.com",
        }
        found = login_markers & names
        if found:
            print(f"[auth] 检测到登录 cookie: {found}")
        return bool(found)
    except Exception:
        return False


def is_logged_in(page: Page) -> bool:
    """通过页面元素、cookies、URL 综合判断是否已经登录"""
    try:
        # 1. 检查 cookies
        if has_login_cookie(page.context):
            return True

        # 2. 检查 URL
        url = page.url
        if "/publish" in url or "/creator/note" in url or "/creator/works" in url:
            return True

        # 3. 检查页面元素
        text_indicators = ["内容管理", "创作灵感", "发布笔记", "作品管理", "数据中心"]
        for text in text_indicators:
            if page.locator(f"text={text}").count() > 0:
                print(f"[auth] 检测到登录页面元素: {text}")
                return True

        return False
    except Exception as e:
        print(f"[auth] 登录检测异常: {e}")
        return False


def wait_for_login(page: Page, timeout_seconds: int = 120) -> bool:
    """轮询等待用户完成登录"""
    print(f"[auth] 等待登录完成,最多 {timeout_seconds} 秒...")
    for i in range(timeout_seconds // 2):
        time.sleep(2)
        # 每 10 秒提示一次
        if i > 0 and i % 5 == 0:
            print(f"[auth] 已等待 {i * 2} 秒,请完成扫码登录...")
        if is_logged_in(page):
            return True
    return False


def manual_save_prompt(page: Page, context: BrowserContext) -> bool:
    """如果自动检测失败,让用户手动确认是否已登录并保存"""
    print("\n" + "=" * 50)
    print("[auth] 自动检测未识别到登录态.")
    print(f"[auth] 当前页面: {page.url}")
    print("[auth] 如果你已经在浏览器里登录成功了,请直接按回车,我会强制保存当前 cookies.")
    print("[auth] 如果还没登录,请先在浏览器里完成登录,再回来按回车.")
    print("=" * 50)
    try:
        input("按回车保存登录态...")
        # 刷新一下页面,确保 cookies 已写入
        page.reload(wait_until="networkidle", timeout=30000)
        save_cookies(context)
        save_local_storage(page)
        return True
    except EOFError:
        # 非交互环境
        return False


def login(headless: bool = config.HEADLESS, manual: bool = True) -> BrowserSession:
    """
    登录小红书创作者中心.
    如果本地有有效 cookies 会先尝试恢复;否则打开浏览器扫码登录.
    返回 BrowserSession 对象,使用完毕后请调用 session.close().
    """
    p = sync_playwright().start()
    browser = p.chromium.launch(
        headless=headless,
        channel="chrome",
        args=["--disable-blink-features=AutomationControlled"]
    )
    context = browser.new_context(
        viewport={"width": 1280, "height": 800},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )

    # 注入脚本隐藏 webdriver 标志
    context.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });
    """)

    page = context.new_page()

    # 先加载 cookies/localStorage
    has_cookies = load_cookies(context)
    if has_cookies:
        load_local_storage(page)

    print(f"[auth] 正在打开 {config.XHS_CREATOR_URL}")
    page.goto(config.XHS_CREATOR_URL, wait_until="networkidle", timeout=60000)

    if is_logged_in(page):
        print("[auth] cookies 有效,已恢复登录状态")
        return BrowserSession(p, browser, context, page)

    print("[auth] cookies 失效或不存在,请扫码登录")

    # 自动等待 + 手动兜底
    if wait_for_login(page, timeout_seconds=120):
        print("[auth] 登录成功(自动检测)")
    elif manual:
        if not manual_save_prompt(page, context):
            session = BrowserSession(p, browser, context, page)
            session.close()
            raise TimeoutError("登录超时或用户取消")
    else:
        print("[auth] 等待登录超时")
        session = BrowserSession(p, browser, context, page)
        session.close()
        raise TimeoutError("登录超时")

    # 保存前先刷新,确保 cookies 已落盘
    page.reload(wait_until="networkidle", timeout=30000)
    save_cookies(context)
    save_local_storage(page)
    return BrowserSession(p, browser, context, page)


def save_current_session(page: Page):
    """手动保存当前会话的 cookies 和 localStorage"""
    page.reload(wait_until="networkidle", timeout=30000)
    save_cookies(page.context)
    save_local_storage(page)


def has_www_login_cookie(context: BrowserContext) -> bool:
    """检查 cookies 中是否有小红书 www 端登录态"""
    try:
        cookies = context.cookies()
        names = {c.get("name", "") for c in cookies}
        # www 端登录态常见标记;web_session 是核心登录凭证
        login_markers = {"web_session", "webId", "a1"}
        found = login_markers & names
        if found:
            print(f"[auth] 检测到 www 端登录 cookie: {found}")
        return bool(found)
    except Exception:
        return False


def is_www_logged_in(page: Page) -> bool:
    """通过页面 URL/元素判断 www 端是否已登录"""
    try:
        if has_www_login_cookie(page.context):
            return True
        url = page.url
        if "/login" not in url:
            # 如果不在登录页且 cookie 里有用户头像/用户名相关元素也可视为登录
            text_indicators = ["我的", "关注", "发现", "推荐"]
            for text in text_indicators:
                if page.locator(f"text={text}").count() > 0:
                    return True
        return False
    except Exception as e:
        print(f"[auth] www 登录检测异常: {e}")
        return False


def wait_for_www_login(page: Page, timeout_seconds: int = 120) -> bool:
    """轮询等待用户完成 www 端登录"""
    print(f"[auth] 等待 www 端登录完成,最多 {timeout_seconds} 秒...")
    for i in range(timeout_seconds // 2):
        time.sleep(2)
        if i > 0 and i % 5 == 0:
            print(f"[auth] 已等待 {i * 2} 秒,请完成扫码登录...")
        if is_www_logged_in(page):
            return True
    return False


def login_www(headless: bool = config.HEADLESS, manual: bool = True) -> BrowserSession:
    """
    登录小红书 www 端(用于获取评论等公开/半公开数据).
    如果本地有有效 www cookies 会先尝试恢复;否则打开浏览器扫码登录.
    """
    p = sync_playwright().start()
    browser = p.chromium.launch(
        headless=headless,
        channel="chrome",
        args=["--disable-blink-features=AutomationControlled"]
    )
    context = browser.new_context(
        viewport={"width": 1280, "height": 800},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    context.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });
    """)

    page = context.new_page()

    # 先加载 www cookies
    has_cookies = load_cookies(context, path=config.WWW_COOKIES_FILE)

    print(f"[auth] 正在打开 {config.XHS_WWW_LOGIN_URL}")
    page.goto(config.XHS_WWW_LOGIN_URL, wait_until="networkidle", timeout=60000)

    if is_www_logged_in(page):
        print("[auth] www cookies 有效,已恢复登录状态")
        save_cookies(context, path=config.WWW_COOKIES_FILE)
        return BrowserSession(p, browser, context, page)

    print("[auth] www cookies 失效或不存在,请扫码登录")

    if wait_for_www_login(page, timeout_seconds=120):
        print("[auth] www 登录成功(自动检测)")
    elif manual:
        if not manual_save_prompt(page, context):
            session = BrowserSession(p, browser, context, page)
            session.close()
            raise TimeoutError("www 端登录超时或用户取消")
    else:
        print("[auth] 等待 www 登录超时")
        session = BrowserSession(p, browser, context, page)
        session.close()
        raise TimeoutError("www 端登录超时")

    page.reload(wait_until="networkidle", timeout=30000)
    save_cookies(context, path=config.WWW_COOKIES_FILE)
    return BrowserSession(p, browser, context, page)


if __name__ == "__main__":
    session = login(headless=False)
    print(f"当前页面: {session.page.url}")
    input("按回车关闭浏览器...")
    session.close()
