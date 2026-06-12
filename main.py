import argparse
import json

from api import XhsApi, xhs_session


def cmd_login(args):
    """仅登录并保存 cookies"""
    with xhs_session(headless=not args.headful) as session:
        print(f"登录成功,当前页面: {session.page.url}")
        if args.keep_open:
            input("按回车关闭浏览器...")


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

        # 先保存到文件,避免控制台编码问题导致数据丢失
        if args.output:
            import pathlib
            pathlib.Path(args.output).write_text(
                json.dumps(result, ensure_ascii=False, indent=2),
                encoding="utf-8"
            )
            print(f"[main] 结果已保存到 {args.output}")

        # 尝试输出到控制台,Windows gbk 控制台可能不支持 emoji
        try:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        except UnicodeEncodeError:
            print(f"[main] 控制台编码不支持完整输出,请查看文件: {args.output or '无'}")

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

    p_explore = sub.add_parser("explore", help="探索创作者中心 API 并打印请求")
    add_common(p_explore)
    p_explore.add_argument("--wait", type=int, default=60, help="监听 API 的秒数")

    p_notes = sub.add_parser("notes", help="获取已发布笔记列表")
    add_common(p_notes)
    p_notes.add_argument("--tab", type=int, default=0, help="筛选 tab: 0=全部, 1=公开, 2=私密")
    p_notes.add_argument("--limit", type=int, default=100, help="最大获取数量")
    p_notes.add_argument("--timeout", type=int, default=60, help="超时时间(秒)")
    p_notes.add_argument("--output", type=str, help="结果保存路径(如 notes.json)")

    args = parser.parse_args()

    if args.command == "login":
        cmd_login(args)
    elif args.command == "explore":
        cmd_explore(args)
    elif args.command == "notes":
        cmd_notes(args)


if __name__ == "__main__":
    main()
