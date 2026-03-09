import pandas as pd
from pathlib import Path

INFILE = Path("data/processed/watch_history.csv")
OUTFILE = Path("data/processed/video_catalog.csv")

def main():
    if not INFILE.exists():
        print(f"Missing file: {INFILE}")
        print("Run parse_takeout.py first.")
        return

    df = pd.read_csv(INFILE).fillna("")

    for col in ["video_id", "url", "watch_text", "raw_context", "watched_at", "source_file"]:
        if col not in df.columns:
            df[col] = ""

    df["title"] = df["watch_text"]
    df["channel_title"] = ""
    df["description"] = df["raw_context"]
    df["published_at"] = ""

    df["search_text"] = (
        df["title"].astype(str) + " | " +
        df["description"].astype(str) + " | " +
        df["url"].astype(str) + " | " +
        df["video_id"].astype(str)
    )

    OUTFILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTFILE, index=False)
    print(f"Saved {len(df)} rows to {OUTFILE}")

if __name__ == "__main__":
    main()