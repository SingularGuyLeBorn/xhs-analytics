"""测试单篇笔记是否有更长时间跨度的趋势数据."""
import json
from xhs_analytics.api import xhs_session

NOTE_ID = "681b8e04000000000303aefa"


def main():
    captured = []
    with xhs_session(headless=False) as session:
        page = session.page

        def handle_response(response):
            url = response.url
            if "datacenter/note" in url:
                try:
                    data = response.json()
                    captured.append({"url": url, "data": data})
                    print(f"[capture] {url}")
                except Exception:
                    pass

        page.on("response", handle_response)

        url = f"https://creator.xiaohongshu.com/statistics/note-detail?noteId={NOTE_ID}"
        print(f"[test] opening {url}")
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(5000)

    out = f"note_trend_{NOTE_ID}.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(captured, f, ensure_ascii=False, indent=2)
    print(f"[test] saved {len(captured)} APIs to {out}")


if __name__ == "__main__":
    main()
