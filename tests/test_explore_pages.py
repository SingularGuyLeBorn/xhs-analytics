import json
import time
from api import xhs_session

PAGES = [
    ("home", "https://creator.xiaohongshu.com/new/home"),
    ("note_manager", "https://creator.xiaohongshu.com/new/note-manager"),
    ("account_overview", "https://creator.xiaohongshu.com/statistics/account/v2"),
    ("content_analysis", "https://creator.xiaohongshu.com/statistics/data-analysis"),
    ("fans_data", "https://creator.xiaohongshu.com/statistics/fans-data"),
    ("note_detail_stats", "https://creator.xiaohongshu.com/statistics/note-detail?noteId=6a2ae26f0000000020038d45"),
    ("public_note", "https://www.xiaohongshu.com/explore/681b8e04000000000303aefa?xsec_token=YBWc5eVxXTtfVT_hBy7i2Me-ch-K9xsTgihVmFLx_iLJc%3D&xsec_source=pc_creatormng"),
]


def main():
    captured = []

    with xhs_session(headless=False) as session:
        page = session.page
        current_page = [""]

        def handle_response(response):
            url = response.url
            host = url.split("/")[2] if "//" in url else ""
            if "/api/" in url or "galaxy" in url:
                try:
                    data = response.json()
                    # 对 creator 域名保存完整响应,其他只保留预览
                    if "creator.xiaohongshu.com" in url:
                        payload = data
                    else:
                        payload = json.dumps(data, ensure_ascii=False)[:500]
                    captured.append({
                        "page": current_page[0],
                        "status": response.status,
                        "url": url,
                        "data": payload
                    })
                except Exception:
                    captured.append({
                        "page": current_page[0],
                        "status": response.status,
                        "url": url,
                        "data": "<non-json>"
                    })

        page.on("response", handle_response)

        for name, url in PAGES:
            current_page[0] = name
            print(f"[explore] opening {name}: {url}")
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=30000)
                page.wait_for_timeout(4000)
            except Exception as e:
                print(f"[explore] goto failed for {name}: {e}")
                continue

            print(f"[explore] {name} loaded, url now: {page.url}")

            if name == "public_note":
                try:
                    html = page.content()
                    idx = html.find("window.__INITIAL_STATE__")
                    has_initial = idx != -1
                    print(f"[explore] public_note __INITIAL_STATE__ found: {has_initial}, html len: {len(html)}")
                    captured.append({
                        "page": "public_note_html",
                        "has_initial_state": has_initial,
                        "html_length": len(html),
                        "final_url": page.url
                    })
                except Exception as e:
                    print(f"[explore] get html failed: {e}")

    out_path = "explored_apis.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(captured, f, ensure_ascii=False, indent=2)
    print(f"[explore] saved {len(captured)} API records to {out_path}")


if __name__ == "__main__":
    main()
