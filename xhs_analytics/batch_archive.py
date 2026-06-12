"""
批量归档小红书已发布笔记的正文、图片和元数据.

用法:
    cd D:/xhs-analytics
    .venv/Scripts/python.exe -m xhs_analytics.batch_archive \
        --input data/raw/notes/my_notes.json \
        --output data/raw/notes/archive \
        --limit 10 \
        --interval 1.0 \
        --max-comments 0
"""

import argparse
import io
import json
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from .public_api import fetch_note_basic, fetch_comments, DEFAULT_USER_AGENT
from . import config


# Windows Git Bash 控制台默认 GBK,带 emoji/中文的 print 会炸,这里强制 UTF-8 输出并替换不可编码字符
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")


LOG_FILE: Optional[io.TextIOWrapper] = None


def log(msg: str) -> None:
    """同时输出到控制台和日志文件."""
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    try:
        print(line)
    except Exception:
        pass
    if LOG_FILE is not None:
        try:
            LOG_FILE.write(line + "\n")
            LOG_FILE.flush()
        except Exception:
            pass


def _download_image(url: str, dest: Path, timeout: int = 30) -> bool:
    """下载单张图片到本地."""
    if not url:
        return False
    try:
        headers = {
            "User-Agent": DEFAULT_USER_AGENT,
            "Accept": "image/webp,image/apng,image/*,*/*;q=0.8",
            "Referer": "https://www.xiaohongshu.com/",
        }
        r = requests.get(url, headers=headers, timeout=timeout, stream=True)
        r.raise_for_status()

        # 从 URL 或 Content-Type 推断扩展名
        parsed = urllib.parse.urlparse(url)
        path = urllib.parse.unquote(parsed.path)
        ext = Path(path).suffix.lower()
        if ext not in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}:
            ct = r.headers.get("Content-Type", "").lower()
            if "webp" in ct:
                ext = ".webp"
            elif "png" in ct:
                ext = ".png"
            elif "gif" in ct:
                ext = ".gif"
            else:
                ext = ".jpg"
            dest = dest.with_suffix(ext)
        else:
            dest = dest.with_suffix(ext)

        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        return True
    except Exception as e:
        print(f"[archive] 下载图片失败 {url}: {e}")
        return False


def archive_note(
    note_id: str,
    xsec_token: str,
    output_dir: Path,
    download_images: bool = True,
    max_comments: int = 0,
    interval: float = 0.5,
    retries: int = 2,
) -> Dict[str, Any]:
    """
    归档单篇笔记.
    返回包含 success, note_id, output_dir, image_count, comment_count 的字典.
    """
    result = {
        "success": False,
        "note_id": note_id,
        "output_dir": str(output_dir),
        "image_count": 0,
        "comment_count": 0,
        "error": None,
    }

    last_error = ""
    for attempt in range(retries + 1):
        basic = fetch_note_basic(note_id, xsec_token)
        if basic.get("success"):
            break
        last_error = basic.get("error", "抓取基础信息失败")
        if attempt < retries:
            wait = 2 ** attempt
            log(f"[archive] {note_id} 第 {attempt + 1} 次尝试失败: {last_error}, {wait}s 后重试...")
            time.sleep(wait)
    else:
        result["error"] = last_error
        return result

    output_dir.mkdir(parents=True, exist_ok=True)

    # 可选: 抓评论
    if max_comments > 0:
        comments = fetch_comments(note_id, xsec_token, max_comments=max_comments)
        if comments.get("success"):
            basic["comments"] = comments.get("comments", [])
            basic["comments_fetched"] = comments.get("count", 0)
            result["comment_count"] = comments.get("count", 0)
        else:
            basic["comments_error"] = comments.get("error")
            basic["comments"] = []

    # 保存 JSON
    json_path = output_dir / "note_detail.json"
    json_path.write_text(json.dumps(basic, ensure_ascii=False, indent=2), encoding="utf-8")

    # 下载图片
    if download_images:
        images_dir = output_dir / "images"
        images_dir.mkdir(parents=True, exist_ok=True)
        for idx, img_url in enumerate(basic.get("images", []), start=1):
            if not img_url:
                continue
            # 先尝试不带扩展名的目标路径,_download_image 会修正
            dest = images_dir / f"{idx:02d}"
            if _download_image(img_url, dest):
                result["image_count"] += 1
            time.sleep(interval)

    result["success"] = True
    return result


def archive_all(
    input_path: Path,
    output_root: Path,
    limit: Optional[int] = None,
    interval: float = 1.0,
    download_images: bool = True,
    max_comments: int = 0,
    only_missing: bool = False,
) -> List[Dict[str, Any]]:
    """批量归档笔记列表."""
    notes = json.loads(input_path.read_text(encoding="utf-8"))
    if not isinstance(notes, list):
        raise ValueError("输入 JSON 必须是笔记列表")

    # 按时间倒序,最新的在前面
    notes = sorted(notes, key=lambda x: x.get("time", ""), reverse=True)
    if limit:
        notes = notes[:limit]

    results: List[Dict[str, Any]] = []
    for i, note in enumerate(notes, start=1):
        note_id = note.get("id") or note.get("note_id")
        xsec = note.get("xsecToken") or note.get("xsec_token", "")
        title = note.get("title", "")
        if not note_id or not xsec:
            results.append({
                "success": False,
                "note_id": note_id,
                "error": "缺少 note_id 或 xsec_token",
            })
            continue

        out_dir = output_root / note_id
        if only_missing and (out_dir / "note_detail.json").exists():
            print(f"[archive] ({i}/{len(notes)}) {note_id} 已存在,跳过")
            results.append({
                "success": True,
                "note_id": note_id,
                "skipped": True,
            })
            continue

        log(f"[archive] ({i}/{len(notes)}) 正在归档 {note_id} {title[:30]}...")
        try:
            res = archive_note(
                note_id,
                xsec,
                out_dir,
                download_images=download_images,
                max_comments=max_comments,
                interval=interval,
            )
            results.append(res)
            if res.get("success") and not res.get("skipped"):
                log(
                    f"[archive]   -> 保存到 {out_dir}, "
                    f"图片 {res.get('image_count', 0)} 张"
                    f"{', 评论 ' + str(res.get('comment_count', 0)) + ' 条' if max_comments > 0 else ''}"
                )
            elif not res.get("success"):
                log(f"[archive]   -> 失败: {res.get('error')}")
        except Exception as e:
            log(f"[archive] ({i}/{len(notes)}) 异常: {e}")
            results.append({"success": False, "note_id": note_id, "error": str(e)})

        if i < len(notes):
            time.sleep(interval)

    return results


def main():
    parser = argparse.ArgumentParser(description="批量归档小红书笔记正文和图片")
    parser.add_argument("--input", type=str, default="data/raw/notes/my_notes.json", help="笔记列表 JSON 路径")
    parser.add_argument("--output", type=str, default="data/raw/notes/archive", help="归档根目录")
    parser.add_argument("--limit", type=int, default=None, help="最多归档多少篇(默认全部)")
    parser.add_argument("--interval", type=float, default=1.0, help="请求间隔(秒)")
    parser.add_argument("--no-images", action="store_true", help="不下载图片")
    parser.add_argument("--max-comments", type=int, default=0, help="同时抓取多少条 top 评论(默认 0)")
    parser.add_argument("--only-missing", action="store_true", help="只归档缺失的笔记")
    parser.add_argument("--log", type=str, default=None, help="日志文件路径")

    args = parser.parse_args()

    input_path = Path(args.input)
    output_root = Path(args.output)

    global LOG_FILE
    log_path = Path(args.log) if args.log else output_root / f"archive_{time.strftime('%Y%m%d_%H%M%S')}.log"
    output_root.mkdir(parents=True, exist_ok=True)
    LOG_FILE = open(log_path, "w", encoding="utf-8", errors="replace")
    log(f"[archive] 启动归档: input={input_path}, output={output_root}")

    results = archive_all(
        input_path,
        output_root,
        limit=args.limit,
        interval=args.interval,
        download_images=not args.no_images,
        max_comments=args.max_comments,
        only_missing=args.only_missing,
    )

    # 保存汇总
    summary_path = output_root / f"archive_summary_{time.strftime('%Y%m%d_%H%M%S')}.json"
    summary_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"[archive] 汇总已保存到 {summary_path}")

    success = sum(1 for r in results if r.get("success"))
    failed = len(results) - success
    log(f"[archive] 完成: 成功 {success}, 失败/跳过 {failed}, 总计 {len(results)}")

    if LOG_FILE is not None:
        LOG_FILE.close()


if __name__ == "__main__":
    main()
