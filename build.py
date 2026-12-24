import gc
import os
import shutil
import subprocess
import tempfile
import uuid
import zipfile
from pathlib import Path

import pymupdf
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from sentence_transformers import SentenceTransformer

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
PDF_PATH = BASE_DIR / "Data" / "Tenancy_dataset.pdf"
OCR_MD = BASE_DIR / "tenancy_ocr.md"
QDRANT_DIR = BASE_DIR / "tenancy_qdrant.db"
ZIP_PATH = BASE_DIR / "tenancy_qdrant.db.zip"

COLLECTION = "model_tenancy_act_2021"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"
CHUNK_SIZE = 900
CHUNK_OVERLAP = 150


def extract_tenancy_text() -> str:
    text = OCR_MD.read_text(encoding="utf-8").strip() if OCR_MD.exists() else ""
    if not text and PDF_PATH.exists():
        with pymupdf.open(PDF_PATH) as doc:
            text = "\n\n".join(
                f"## Page {i+1}\n{p.get_text('text').strip()}"
                for i, p in enumerate(doc)
                if p.get_text("text").strip()
            ).strip()
    if not text and PDF_PATH.exists():
        tess = shutil.which("tesseract") or r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        if Path(tess).exists():
            pages = []
            with tempfile.TemporaryDirectory() as tmp, pymupdf.open(PDF_PATH) as doc:
                for i, page in enumerate(doc):
                    img = Path(tmp) / f"p{i+1}.png"
                    page.get_pixmap(dpi=250).save(img)
                    out = subprocess.run(
                        [tess, str(img), "stdout", "--psm", "6"],
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        check=True,
                    ).stdout.strip()
                    if out:
                        pages.append(f"## Page {i+1}\n{out}")
            text = "\n\n".join(pages).strip()
            if text:
                OCR_MD.write_text(text, encoding="utf-8")
    return text


def build_chunks(text: str, source: str = "Tenancy_dataset.pdf") -> list[dict]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    raw_chunks = [c.strip() for c in splitter.split_text(text) if c.strip()]
    return [
        {
            "id": str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{COLLECTION}:{i}:{chunk}")),
            "text": chunk,
            "source": source,
            "chunk_index": i,
        }
        for i, chunk in enumerate(raw_chunks)
    ]


def main() -> None:
    text = extract_tenancy_text()
    chunks = build_chunks(text, source=PDF_PATH.name)
    print(f"Chars: {len(text)} | Chunks: {len(chunks)}")
    if not chunks:
        raise RuntimeError(
            "0 chunks extracted. Install Tesseract or save OCR text to tenancy_ocr.md."
        )

    encoder = SentenceTransformer(EMBED_MODEL)
    vectors = encoder.encode(
        [c["text"] for c in chunks],
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    if QDRANT_DIR.exists():
        shutil.rmtree(QDRANT_DIR)

    client = QdrantClient(path=str(QDRANT_DIR))
    client.create_collection(
        collection_name=COLLECTION,
        vectors_config=VectorParams(size=vectors.shape[1], distance=Distance.COSINE),
    )
    points = [
        PointStruct(
            id=c["id"],
            vector=vectors[i].tolist(),
            payload={
                "text": c["text"],
                "source": c["source"],
                "chunk_index": c["chunk_index"],
            },
        )
        for i, c in enumerate(chunks)
    ]
    client.upsert(collection_name=COLLECTION, points=points)
    client.close()
    del client
    gc.collect()

    # Store files relative to QDRANT_DIR so unpacking into QDRANT_DIR has no nested folder
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(QDRANT_DIR.rglob("*")):
            if f.is_file() and not f.name.endswith(("-wal", "-shm", "-journal", ".lock")):
                zf.write(f, arcname=f.relative_to(QDRANT_DIR))

    print("Exported:", ZIP_PATH.resolve())


if __name__ == "__main__":
    main()
