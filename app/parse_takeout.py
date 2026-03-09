from pathlib import Path
from bs4 import BeautifulSoup
import pandas as pd
import json
import re

ROOT = Path("data/raw")
OUT = Path("data/processed/watch_history.csv")

VIDEO_RE = re.compile(r"(?:youtube\.com/watch\?v=|youtu\.be/)([A-Za-z0-9_-]{11})")

def extract_video_id(url: str):
    m = VIDEO_RE.search(url or "")
    return m.group(1) if m else None

def parse_html(path: Path):
    rows = []
    html = path.read_text(errors="ignore")
    soup = BeautifulSoup(html, "lxml")

    for a in soup.find_all("a", href=True):
        href = a["href"]
        vid = extract_video_id(href)
        if not vid:
            continue

        title = a.get_text(" ", strip=True)
        parent_text = a.parent.get_text(" ", strip=True) if a.parent else title

        rows.append({
            "video_id": vid,
            "url": href,
            "watched_at": None,
            "watch_text": title,
            "source_file": str(path),
            "raw_context": parent_text
        })
    return rows

def walk_json(obj, rows, path_str):
    if isinstance(obj, dict):
        for v in obj.values():
            if isinstance(v, str):
                vid = extract_video_id(v)
                if vid:
                    rows.append({
                        "video_id": vid,
                        "url": v,
                        "watched_at": None,
                        "watch_text": "",
                        "source_file": path_str,
                        "raw_context": json.dumps(obj, ensure_ascii=False)[:1000]
                    })
            else:
                walk_json(v, rows, path_str)
    elif isinstance(obj, list):
        for item in obj:
            walk_json(item, rows, path_str)

def parse_json(path: Path):
    rows = []
    try:
        obj = json.loads(path.read_text(errors="ignore"))
        walk_json(obj, rows, str(path))
    except Exception:
        pass
    return rows

def main():
    rows = []
    for path in ROOT.rglob("*"):
        if path.suffix.lower() == ".html":
            rows.extend(parse_html(path))
        elif path.suffix.lower() == ".json":
            rows.extend(parse_json(path))

    df = pd.DataFrame(rows).drop_duplicates(subset=["video_id", "url", "source_file"])
    df.to_csv(OUT, index=False)
    print(f"Saved {len(df)} rows to {OUT}")

if __name__ == "__main__":
    main()
