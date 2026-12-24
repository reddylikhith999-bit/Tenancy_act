import gc, os, shutil, subprocess, tempfile, zipfile
from pathlib import Path
import pymupdf
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from sentence_transformers import SentenceTransformer

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
load_dotenv()

PDF_PATH = Path(r"C:\Users\1\Desktop\Tenancy act\Data\Tenancy_dataset.pdf")
OCR_MD = Path("tenancy_ocr.md")
QDRANT_DIR = Path("tenancy_qdrant.db")
ZIP_PATH = Path("tenancy_qdrant.db.zip")
COLLECTION = "model_tenancy_act_2021"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"

# 1. Extract text (saved OCR md -> PDF text -> Tesseract OCR)
text = OCR_MD.read_text(encoding="utf-8").strip() if OCR_MD.exists() else ""
if not text and PDF_PATH.exists():
    with pymupdf.open(PDF_PATH) as doc:
        text = "\n\n".join(f"## Page {i+1}\n{p.get_text('text').strip()}" for i, p in enumerate(doc) if p.get_text("text").strip()).strip()
if not text and PDF_PATH.exists():
    tess = shutil.which("tesseract") or r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if Path(tess).exists():
        pages = []
        with tempfile.TemporaryDirectory() as tmp, pymupdf.open(PDF_PATH) as doc:
            for i, page in enumerate(doc):
                img = Path(tmp) / f"p{i+1}.png"
                page.get_pixmap(dpi=250).save(img)
                out = subprocess.run([tess, str(img), "stdout", "--psm", "6"], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout.strip()
                if out:
                    pages.append(f"## Page {i+1}\n{out}")
        text = "\n\n".join(pages).strip()
        if text:
            OCR_MD.write_text(text, encoding="utf-8")

chunks = [
    {"text": c.strip(), "source": PDF_PATH.name}
    for c in RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=150).split_text(text)
    if c.strip()
]
print(f"Chars: {len(text)} | Chunks: {len(chunks)}")
if not chunks:
    raise RuntimeError("0 chunks extracted. Install Tesseract or save OCR text to tenancy_ocr.md.")

# 2. Embed, index into Qdrant & zip
encoder = SentenceTransformer(EMBED_MODEL)
vectors = encoder.encode([c["text"] for c in chunks], normalize_embeddings=True, show_progress_bar=False)

if QDRANT_DIR.exists():
    shutil.rmtree(QDRANT_DIR)
client = QdrantClient(path=str(QDRANT_DIR))
client.create_collection(COLLECTION, vectors_config=VectorParams(size=vectors.shape[1], distance=Distance.COSINE))
client.upsert(COLLECTION, [PointStruct(id=i, vector=vectors[i].tolist(), payload=chunks[i]) for i in range(len(chunks))])
client.close()
del client
gc.collect()

with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
    for f in QDRANT_DIR.rglob("*"):
        if f.is_file() and not f.name.endswith(("-wal", "-shm", "-journal", ".lock")):
            zf.write(f, arcname=f.relative_to(QDRANT_DIR.parent))
print("Exported:", ZIP_PATH.resolve())


