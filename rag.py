import os
import shutil
import tempfile
import uuid
import zipfile
from pathlib import Path

import streamlit as st
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from sentence_transformers import SentenceTransformer

try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:  # pragma: no cover
    RecursiveCharacterTextSplitter = None

BASE_DIR = Path(__file__).resolve().parent
OCR_PATH = BASE_DIR / "tenancy_ocr.md"
DB_ZIP_PATH = BASE_DIR / "tenancy_qdrant.db.zip"

COLLECTION = "model_tenancy_act_2021"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"
CHUNK_SIZE = 900
CHUNK_OVERLAP = 150


def _resolve_qdrant_dir() -> Path:
    is_cloud = (
        os.environ.get("STREAMLIT_SERVER_HEADLESS") == "true"
        or os.environ.get("STREAMLIT_SHARING_MODE") is not None
        or Path("/mount/src").exists()
    )
    if is_cloud:
        return Path(tempfile.gettempdir()) / "tenancy_qdrant.db"
    return BASE_DIR / "tenancy_qdrant.db"


QDRANT_DIR = _resolve_qdrant_dir()


def _load_chunks(md_path: Path) -> list[str]:
    if not md_path.exists():
        return []
    text = md_path.read_text(encoding="utf-8").strip()
    if not text:
        return []

    if RecursiveCharacterTextSplitter is not None:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
        )
        raw_chunks = splitter.split_text(text)
    else:
        raw_chunks = text.split("\n\n")

    return [c.strip() for c in raw_chunks if c and c.strip()]


def _has_qdrant_storage(target_dir: Path) -> bool:
    return (target_dir / "meta.json").exists() or (target_dir / "collection").exists()


def _maybe_unpack_zip(target_dir: Path, zip_path: Path) -> None:
    if not zip_path.exists() or _has_qdrant_storage(target_dir):
        return

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(tmp_path)

        nested = tmp_path / "tenancy_qdrant.db"
        source_dir = nested if nested.is_dir() else tmp_path

        if target_dir.exists():
            shutil.rmtree(target_dir)
        shutil.copytree(source_dir, target_dir)


@st.cache_resource(show_spinner="Initializing Qdrant index...")
def _get_clients():
    encoder = SentenceTransformer(EMBED_MODEL)
    QDRANT_DIR.mkdir(parents=True, exist_ok=True)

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
                    payload={
                        "text": chunk,
                        "source": OCR_PATH.name,
                        "chunk_index": i,
                    },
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

    passages: list[str] = []
    for h in hits:
        text = ((h.payload or {}).get("text") or "").strip()
        if text:
            passages.append(text)
    return passages
