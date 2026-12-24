from pathlib import Path
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

QDRANT_DIR = Path("tenancy_qdrant.db")
COLLECTION = "model_tenancy_act_2021"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"

_encoder = None
_client = None

def _get_clients():
    global _encoder, _client
    if _encoder is None:
        _encoder = SentenceTransformer(EMBED_MODEL)
    if _client is None:
        _client = QdrantClient(path=str(QDRANT_DIR))
    return _encoder, _client

def search_tenancy(query: str, top_k: int = 4) -> list[str]:
    encoder, client = _get_clients()
    vec = encoder.encode([query], normalize_embeddings=True, show_progress_bar=False)[0].tolist()
    hits = client.query_points(collection_name=COLLECTION, query=vec, limit=top_k).points
    return [h.payload.get("text", "") for h in hits if h.payload]

