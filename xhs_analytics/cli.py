import argparse
import json
import pathlib
import time
from typing import Dict, Any

from .api import XhsApi, xhs_session
from . import config
from .report import save_report
from .public_api import fetch_note_detail, render_cheat_report, fetch_creator_view_count
from .auth import login_www


def _save_json(data: Any, path: pathlib.Path) -> str:
    """保存 JSON 到指定路径,返回路径字符串"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(path)


def _print_result(data: Any, output_path: str):
    """尝试打印,失败则提示查看文件"""
    try:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    except UnicodeEncodeError:
        print(f"[main] 控制台编码不支持完整输出,请查看文件: {output_path}")


def cmd_login(args):
    """仅登录并保存 cookies"""
    with xhs_session(headless=not args.headful) as session:
        print(f"登录成功,当前页面: {session.page.url}")
        if args.keep_open:
            input("按回车关闭浏览器...")


def cmd_login_www(args):
    """登录小红书 www 端并保存 cookies(用于抓取评论)"""
    session = login_www(headless=not args.headful)
    print(f"www 端登录成功,当前页面: {session.page.url}")
    if args.keep_open:
        input("按回车关闭浏览器...")
    session.close()


def cmd_explore(args):
    """探索并打印创作者中心的 API"""
    with xhs_session(headless=not args.headful) as session:
        api = XhsApi(session.page)
        api.explore_apis(wait_seconds=args.wait)
        if args.keep_open:
            input("按回车关闭浏览器...")


def cmd_notes(args):
    """获取已发布笔记列表"""
    with xhs_session(headless=not args.headful) as session:
        api = XhsApi(session.page)
        result = api.get_user_notes(tab=args.tab, limit=args.limit, timeout=args.timeout * 1000)

        out_path = pathlib.Path(args.output) if args.output else config.DATA_DIR / "raw" / "notes" / "my_notes.json"
        saved = _save_json(result, out_path)
        print(f"[main] 结果已保存到 {saved}")

        _print_result(result, saved)

        if args.keep_open:
            input("按回车关闭浏览器...")


def cmd_account(args):
    """获取账号概览数据"""
    with xhs_session(headless=not args.headful) as session:
        api = XhsApi(session.page)
        result = api.get_account_overview()

        out_path = pathlib.Path(args.output) if args.output else config.DATA_DIR / "raw" / "account" / "account_overview.json"
        saved = _save_json(result, out_path)
        print(f"[main] 账号概览已保存到 {saved}")
        _print_result(result, saved)

        if args.keep_open:
            input("按回车关闭浏览器...")


def cmd_content(args):
    """获取内容分析数据"""
    with xhs_session(headless=not args.headful) as session:
        api = XhsApi(session.page)
        result = api.get_content_analysis(page_size=args.page_size, page_num=args.page_num)

        out_path = pathlib.Path(args.output) if args.output else config.DATA_DIR / "raw" / "content" / "content_analysis.json"
        saved = _save_json(result, out_path)
        print(f"[main] 内容分析已保存到 {saved}")
        _print_result(result, saved)

        if args.keep_open:
            input("按回车关闭浏览器...")


def cmd_trend(args):
    """获取单篇笔记受众趋势数据"""
    with xhs_session(headless=not args.headful) as session:
        api = XhsApi(session.page)
        result = api.get_note_trend(args.note_id)

        out_path = pathlib.Path(args.output) if args.output else config.DATA_DIR / "raw" / "notes" / "trends" / f"note_trend_{args.note_id}.json"
        saved = _save_json(result, out_path)
        print(f"[main] 单篇笔记趋势已保存到 {saved}")
        _print_result(result, saved)

        if args.keep_open:
            input("按回车关闭浏览器...")


def cmd_stats(args):
    """获取单篇笔记创作者中心统计数据"""
    with xhs_session(headless=not args.headful) as session:
        api = XhsApi(session.page)
        result = api.get_note_statistics(args.note_id)

        out_path = pathlib.Path(args.output) if args.output else config.DATA_DIR / "raw" / "notes" / "stats" / f"note_stats_{args.note_id}.json"
        saved = _save_json(result, out_path)
        print(f"[main] 单篇笔记统计已保存到 {saved}")
        _print_result(result, saved)

        if args.keep_open:
            input("按回车关闭浏览器...")


def cmd_fans(args):
    """获取粉丝数据"""
    with xhs_session(headless=not args.headful) as session:
        api = XhsApi(session.page)
        result = api.get_fans_data()

        out_path = pathlib.Path(args.output) if args.output else config.DATA_DIR / "raw" / "fans" / "fans_data.json"
        saved = _save_json(result, out_path)
        print(f"[main] 粉丝数据已保存到 {saved}")
        _print_result(result, saved)

        if args.keep_open:
            input("按回车关闭浏览器...")


def cmd_note_detail(args):
    """抓取单篇笔记的公开详情(标题/正文/互动数/评论)"""
    result = fetch_note_detail(args.note_id, args.xsec_token, max_comments=args.max_comments)

    view_count = args.view_count
    if view_count is None:
        print("[main] 未提供 view_count,尝试从创作者中心获取...")
        view_count = fetch_creator_view_count(args.note_id)
        if view_count is not None:
            print(f"[main] 获取到 view_count: {view_count}")

    out_dir = pathlib.Path(args.output) if args.output else config.DATA_DIR / "raw" / "notes" / "detail"
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"note_detail_{args.note_id}.json"
    saved_json = _save_json(result, json_path)
    print(f"[main] 笔记详情 JSON 已保存到 {saved_json}")

    # 同时生成 cheat-on-content 风格的 report.md
    md_path = out_dir / f"report_{args.note_id}.md"
    md_path.write_text(render_cheat_report(result, view_count=view_count), encoding="utf-8")
    print(f"[main] cheat report 已保存到 {md_path}")

    _print_result(result, saved_json)


def cmd_adapter(args):
    """cheat-on-content adapter 入口:抓取笔记并写入 video_folder/report.md"""
    video_folder = pathlib.Path(args.video_folder)
    video_folder.mkdir(parents=True, exist_ok=True)

    result = fetch_note_detail(args.note_id, args.xsec_token, max_comments=args.max_comments)

    view_count = args.view_count
    if view_count is None:
        print("[adapter] 未提供 view_count,尝试从创作者中心获取...")
        view_count = fetch_creator_view_count(args.note_id)
        if view_count is not None:
            print(f"[adapter] 获取到 view_count: {view_count}")

    json_path = video_folder / "note_detail.json"
    _save_json(result, json_path)

    report_path = video_folder / "report.md"
    report_path.write_text(render_cheat_report(result, view_count=view_count), encoding="utf-8")
    print(f"[adapter] report 已写入 {report_path}")


def cmd_report(args):
    """生成数据汇总报告(Markdown + HTML)"""
    report_dir = pathlib.Path(args.output) if args.output else None
    top_n = len(json.loads((config.DATA_DIR / "raw" / "notes" / "my_notes.json").read_text(encoding="utf-8"))) if args.all else args.top_n
    latest_n = top_n if args.all else args.latest_n
    paths = save_report(report_dir, top_n=top_n, latest_n=latest_n)
    print(f"[main] Markdown 报告已保存到: {paths['markdown']}")
    print(f"[main] HTML 报告已保存到: {paths['html']}")


def cmd_batch_trend(args):
    """批量: 读取笔记列表,抓取每篇笔记的受众趋势,跳过已有数据的"""
    notes_path = pathlib.Path(args.input) if args.input else config.DATA_DIR / "raw" / "notes" / "my_notes.json"
    if not notes_path.exists():
        print(f"[main] 输入文件不存在: {notes_path}")
        return

    notes = json.loads(notes_path.read_text(encoding="utf-8"))
    if not isinstance(notes, list):
        print("[main] 输入文件格式错误,应为笔记列表 JSON")
        return

    limit = args.limit or len(notes)
    notes = notes[:limit]

    trends_dir = config.DATA_DIR / "raw" / "notes" / "trends"
    trends_dir.mkdir(parents=True, exist_ok=True)

    results = []
    with xhs_session(headless=not args.headful) as session:
        api = XhsApi(session.page)
        for idx, note in enumerate(notes, 1):
            note_id = note.get("id")
            if not note_id:
                continue

            trend_path = trends_dir / f"note_trend_{note_id}.json"

            # 检查是否已有有效数据
            if not args.force and trend_path.exists():
                existing = json.loads(trend_path.read_text(encoding="utf-8"))
                if existing.get("data", {}).get("no_data", True) is False:
                    print(f"[main] [{idx}/{len(notes)}] {note_id} 已有 trend 数据,跳过")
                    continue

            print(f"[main] [{idx}/{len(notes)}] 正在抓取 {note_id} trend ...")
            trend = api.get_note_trend(note_id)
            _save_json(trend, trend_path)
            results.append({
                "id": note_id,
                "title": note.get("title", ""),
                "has_data": not trend.get("data", {}).get("no_data", True)
            })
            if idx < len(notes):
                time.sleep(args.interval)

    out_path = pathlib.Path(args.output) if args.output else config.DATA_DIR / "processed" / "notes" / "batch_trend_status.json"
    saved = _save_json(results, out_path)
    print(f"[main] 批量 trend 状态已保存到 {saved}")

    if args.keep_open:
        input("按回车关闭浏览器...")


def cmd_batch(args):
    """批量: 读取笔记列表,抓取每篇笔记的统计并合并"""
    notes_path = pathlib.Path(args.input) if args.input else config.DATA_DIR / "raw" / "notes" / "my_notes.json"
    if not notes_path.exists():
        print(f"[main] 输入文件不存在: {notes_path}")
        return

    notes = json.loads(notes_path.read_text(encoding="utf-8"))
    if not isinstance(notes, list):
        print("[main] 输入文件格式错误,应为笔记列表 JSON")
        return

    limit = args.limit or len(notes)
    notes = notes[:limit]

    results = []
    with xhs_session(headless=not args.headful) as session:
        api = XhsApi(session.page)
        for idx, note in enumerate(notes, 1):
            note_id = note.get("id")
            if not note_id:
                continue
            print(f"[main] [{idx}/{len(notes)}] 正在抓取 {note_id} ...")
            stats = api.get_note_statistics(note_id)
            results.append({
                "id": note_id,
                "title": note.get("title", ""),
                "statistics": stats
            })
            if idx < len(notes):
                time.sleep(args.interval)

    out_path = pathlib.Path(args.output) if args.output else config.DATA_DIR / "processed" / "notes" / "batch_note_stats.json"
    saved = _save_json(results, out_path)
    print(f"[main] 批量统计已保存到 {saved}")

    if args.keep_open:
        input("按回车关闭浏览器...")


def main():
    parser = argparse.ArgumentParser(description="小红书数据工具")
    sub = parser.add_subparsers(dest="command", required=True)

    # 通用参数
    def add_common(p):
        p.add_argument("--headful", action="store_true", help="显示浏览器界面(默认 headless)")
        p.add_argument("--keep-open", action="store_true", help="操作完成后保持浏览器打开")

    p_login = sub.add_parser("login", help="扫码登录并保存 cookies")
    add_common(p_login)

    p_login_www = sub.add_parser("login-www", help="扫码登录小红书 www 端并保存 cookies(用于评论)")
    add_common(p_login_www)

    p_explore = sub.add_parser("explore", help="探索创作者中心 API 并打印请求")
    add_common(p_explore)
    p_explore.add_argument("--wait", type=int, default=60, help="监听 API 的秒数")

    p_notes = sub.add_parser("notes", help="获取已发布笔记列表")
    add_common(p_notes)
    p_notes.add_argument("--tab", type=int, default=0, help="筛选 tab: 0=全部, 1=公开, 2=私密")
    p_notes.add_argument("--limit", type=int, default=100, help="最大获取数量")
    p_notes.add_argument("--timeout", type=int, default=60, help="超时时间(秒)")
    p_notes.add_argument("--output", type=str, help="结果保存路径(默认 data/raw/notes/my_notes.json)")

    p_account = sub.add_parser("account", help="获取账号概览数据")
    add_common(p_account)
    p_account.add_argument("--output", type=str, help="结果保存路径(默认 data/raw/account/account_overview.json)")

    p_content = sub.add_parser("content", help="获取内容分析数据")
    add_common(p_content)
    p_content.add_argument("--page-size", type=int, default=20, help="每页数量")
    p_content.add_argument("--page-num", type=int, default=1, help="页码")
    p_content.add_argument("--output", type=str, help="结果保存路径(默认 data/raw/content/content_analysis.json)")

    p_trend = sub.add_parser("trend", help="获取单篇笔记受众趋势数据")
    add_common(p_trend)
    p_trend.add_argument("note_id", help="笔记 ID")
    p_trend.add_argument("--output", type=str, help="结果保存路径(默认 data/raw/notes/trends/note_trend_<id>.json)")

    p_stats = sub.add_parser("stats", help="获取单篇笔记统计数据")
    add_common(p_stats)
    p_stats.add_argument("note_id", help="笔记 ID")
    p_stats.add_argument("--output", type=str, help="结果保存路径(默认 data/raw/notes/stats/note_stats_<id>.json)")

    p_fans = sub.add_parser("fans", help="获取粉丝数据")
    add_common(p_fans)
    p_fans.add_argument("--output", type=str, help="结果保存路径(默认 data/raw/fans/fans_data.json)")

    p_batch = sub.add_parser("batch", help="批量抓取每篇笔记的统计")
    add_common(p_batch)
    p_batch.add_argument("--input", type=str, help="笔记列表 JSON(默认 data/raw/notes/my_notes.json)")
    p_batch.add_argument("--output", type=str, help="输出路径(默认 data/processed/notes/batch_note_stats.json)")
    p_batch.add_argument("--limit", type=int, default=None, help="最多处理多少篇")
    p_batch.add_argument("--interval", type=float, default=2.0, help="请求间隔(秒)")

    p_note_detail = sub.add_parser("note-detail", help="抓取单篇笔记公开详情(含评论)")
    add_common(p_note_detail)
    p_note_detail.add_argument("note_id", help="笔记 ID")
    p_note_detail.add_argument("--xsec-token", required=True, help="笔记的 xsec_token")
    p_note_detail.add_argument("--max-comments", type=int, default=20, help="最多抓取评论数(默认 20)")
    p_note_detail.add_argument("--view-count", type=int, default=None, help="从创作者中心补充的浏览量")
    p_note_detail.add_argument("--output", type=str, help="输出目录(默认 data/raw/notes/detail)")

    p_adapter = sub.add_parser("adapter", help="cheat-on-content adapter:生成 video_folder/report.md")
    add_common(p_adapter)
    p_adapter.add_argument("note_id", help="笔记 ID")
    p_adapter.add_argument("video_folder", help="视频/笔记目录路径")
    p_adapter.add_argument("--xsec-token", required=True, help="笔记的 xsec_token")
    p_adapter.add_argument("--max-comments", type=int, default=20, help="最多抓取评论数(默认 20)")
    p_adapter.add_argument("--view-count", type=int, default=None, help="从创作者中心补充的浏览量")

    p_report = sub.add_parser("report", help="生成本地数据汇总报告")
    p_report.add_argument("--output", type=str, help="报告输出目录(默认 data/reports)")
    p_report.add_argument("--all", action="store_true", help="显示全部笔记(默认 Top 10 / Latest 10)")
    p_report.add_argument("--top-n", type=int, default=10, help="Top 笔记数量(默认 10)")
    p_report.add_argument("--latest-n", type=int, default=10, help="最新笔记数量(默认 10)")

    p_batch_trend = sub.add_parser("batch-trend", help="批量抓取每篇笔记的受众趋势")
    add_common(p_batch_trend)
    p_batch_trend.add_argument("--input", type=str, help="笔记列表 JSON(默认 data/raw/notes/my_notes.json)")
    p_batch_trend.add_argument("--output", type=str, help="状态输出路径(默认 data/processed/notes/batch_trend_status.json)")
    p_batch_trend.add_argument("--limit", type=int, default=None, help="最多处理多少篇")
    p_batch_trend.add_argument("--interval", type=float, default=2.0, help="请求间隔(秒)")
    p_batch_trend.add_argument("--force", action="store_true", help="强制重试已有数据的笔记")

    args = parser.parse_args()

    if args.command == "login":
        cmd_login(args)
    elif args.command == "explore":
        cmd_explore(args)
    elif args.command == "notes":
        cmd_notes(args)
    elif args.command == "account":
        cmd_account(args)
    elif args.command == "content":
        cmd_content(args)
    elif args.command == "trend":
        cmd_trend(args)
    elif args.command == "stats":
        cmd_stats(args)
    elif args.command == "fans":
        cmd_fans(args)
    elif args.command == "batch":
        cmd_batch(args)
    elif args.command == "report":
        cmd_report(args)
    elif args.command == "batch-trend":
        cmd_batch_trend(args)
    elif args.command == "login-www":
        cmd_login_www(args)
    elif args.command == "note-detail":
        cmd_note_detail(args)
    elif args.command == "adapter":
        cmd_adapter(args)


if __name__ == "__main__":
    main()
