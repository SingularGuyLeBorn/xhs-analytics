import json
import re
from api import xhs_session

NOTE_ID = "681b8e04000000000303aefa"
XSEC = "YBWc5eVxXTtfVT_hBy7i2Me-ch-K9xsTgihVmFLx_iLJc="

URLS = [
    f"https://www.xiaohongshu.com/explore/{NOTE_ID}?xsec_token={XSEC}&xsec_source=pc_creatormng",
    f"https://www.xiaohongshu.com/explore/{NOTE_ID}",
]


def extract_initial_state(html):
    m = re.search(r"window\.__INITIAL_STATE__\s*=\s*({.*?})<", html, re.DOTALL)
    if not m:
        return None
    raw = m.group(1)
    # try to find the full object by brace matching
    start = html.find("window.__INITIAL_STATE__")
    if start == -1:
        return None
    brace = html.find("{", start)
    depth = 0
    end = brace
    in_str = False
    escape = False
    for i in range(brace, len(html)):
        ch = html[i]
        if in_str:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                end = i
                break
    raw = html[brace:end+1]
    raw = re.sub(r"\bundefined\b", "null", raw)
    raw = re.sub(r"\bNaN\b", "null", raw)
    raw = re.sub(r"\bInfinity\b", "null", raw)
    try:
        return json.loads(raw)
    except Exception as e:
        return {"parse_error": str(e), "raw_prefix": raw[:500]}


def main():
    with xhs_session(headless=False) as session:
        page = session.page
        for url in URLS:
            print(f"[test] opening {url}")
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(3000)
            print(f"[test] final url: {page.url}")
            html = page.content()
            state = extract_initial_state(html)
            print(f"[test] __INITIAL_STATE__ parsed: {state is not None}")
            if isinstance(state, dict):
                keys = list(state.keys())
                print(f"[test] top keys: {keys}")
                # Look for note info
                note = state.get("note", {}).get("noteDetailMap", {}).get(NOTE_ID, {})
                if note:
                    print(f"[test] note title: {note.get('title', '')[:50]}")
                    print(f"[test] desc: {str(note.get('desc', ''))[:100]}")
            print()


if __name__ == "__main__":
    main()
