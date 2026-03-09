import streamlit as st
import chromadb
from sentence_transformers import SentenceTransformer

DB_PATH = "data/processed/chroma_db"
COLLECTION_NAME = "youtube_history"

st.set_page_config(page_title="YouTube Memory Agent", layout="wide")
st.title("YouTube Memory Agent")
st.write("Describe the video you remember in normal language.")

client = chromadb.PersistentClient(path=DB_PATH)
collection = client.get_collection(COLLECTION_NAME)
model = SentenceTransformer("all-MiniLM-L6-v2")

query = st.text_area(
    "What do you remember about the video?",
    placeholder="A step-by-step video about building a directory website with AI, including frontend, backend, emails, and the full setup..."
)

if st.button("Find it") and query.strip():
    q_emb = model.encode([query]).tolist()[0]
    results = collection.query(query_embeddings=[q_emb], n_results=10)

    metas = results["metadatas"][0]
    docs = results["documents"][0]

    for i, (meta, doc) in enumerate(zip(metas, docs), start=1):
        st.subheader(f"{i}. {meta.get('title') or '(No title found)'}")

        if meta.get("url"):
            st.markdown(f"[Open video]({meta['url']})")

        if meta.get("watched_at"):
            st.write(f"Watched at: {meta['watched_at']}")

        st.caption(doc[:500] + ("..." if len(doc) > 500 else ""))
        st.divider()