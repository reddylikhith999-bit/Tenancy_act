import os
import uuid
import zipfile
from pathlib import Path
import streamlit as st
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent
OCR_PATH = BASE_DIR / "tenancy_ocr.md"
DB_ZIP_PATH = BASE_DIR / "tenancy_qdrant.db.zip"

COLLECTION = "model_tenancy_act_2021"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"

# Use /tmp on Streamlit Community Cloud to avoid repo-mount lock/permission issues
if os.environ.get("STREAMLIT_SERVER_HEADLESS") == "true":
    QDRANT_DIR = Path("/tmp/tenancy_qdrant.db")
else:
    QDRANT_DIR = BASE_DIR / "tenancy_qdrant.db"


def _load_chunks(md_path: Path) -> list[str]:
    if not md_path.exists():
        return []
    text = md_path.read_text(encoding="utf-8")
    return [c.strip() for c in text.split("\n\n") if c.strip()]


def _maybe_unpack_zip(target_dir: Path, zip_path: Path) -> None:
    if not zip_path.exists():
        return
    if any(target_dir.iterdir()):
        return
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(target_dir)


@st.cache_resource(show_spinner="Initializing Qdrant index...")
def _get_clients():
    encoder = SentenceTransformer(EMBED_MODEL)
    QDRANT_DIR.mkdir(parents=True, exist_ok=True)

    # Prefer prebuilt archive on fresh Cloud /tmp if available
    if os.environ.get("STREAMLIT_SERVER_HEADLESS") == "true":
        _maybe_unpack_zip(QDRANT_DIR, DB_ZIP_PATH)

    client = QdrantClient(path=str(QDRANT_DIR))

    existing = {c.name for c in client.get_collections().collections}
    if COLLECTION not in existing:
        chunks = _load_chunks(OCR_PATH)
        if chunks:
            vectors = encoder.encode(
                chunks, normalize_embeddings=True, show_progress_bar=False
            )
            client.create_collection(
                collection_name=COLLECTION,
                vectors_config=VectorParams(
                    size=len(vectors[0]), distance=Distance.COSINE
                ),
            )
            points = [
                PointStruct(
                    id=str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{COLLECTION}:{i}:{chunk}")),
                    vector=vec.tolist(),
                    payload={"text": chunk, "chunk_index": i},
                )
                for i, (chunk, vec) in enumerate(zip(chunks, vectors))
            ]
            client.upsert(collection_name=COLLECTION, points=points)

    return encoder, client


def search_tenancy(query: str, top_k: int = 4) -> list[str]:
    encoder, client = _get_clients()
    vec = encoder.encode(
        [query], normalize_embeddings=True, show_progress_bar=False
    )[0].tolist()
    hits = client.query_points(
        collection_name=COLLECTION, query=vec, limit=top_k
    ).points
    return [h.payload.get("text", "") for h in hits if h.payload]
