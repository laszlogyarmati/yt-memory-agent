import pandas as pd
import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path

CATALOG = Path("data/processed/video_catalog.csv")
DB_PATH = "data/processed/chroma_db"
COLLECTION_NAME = "youtube_history"

def main():
    if not CATALOG.exists():
        print(f"Missing file: {CATALOG}")
        print("Run enrich_youtube.py first.")
        return

    df = pd.read_csv(CATALOG).fillna("")

    if len(df) == 0:
        print("video_catalog.csv is empty.")
        return

    model = SentenceTransformer("all-MiniLM-L6-v2")

    client = chromadb.PersistentClient(path=DB_PATH)

    try:
        client.delete_collection(COLLECTION_NAME)
    except:
        pass

    collection = client.create_collection(COLLECTION_NAME)

    texts = df["search_text"].astype(str).tolist()
    ids = [str(i) for i in range(len(df))]
    embeddings = model.encode(texts, show_progress_bar=True).tolist()

    metadatas = []
    for _, row in df.iterrows():
        metadatas.append({
            "video_id": str(row.get("video_id", "")),
            "title": str(row.get("title", "")),
            "url": str(row.get("url", "")),
            "watched_at": str(row.get("watched_at", ""))
        })

    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"Indexed {len(ids)} videos into {DB_PATH}")

if __name__ == "__main__":
    main()