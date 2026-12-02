"""Steps 2-3 of RAG: embed chunks, then find the chunks closest to a question (vector search).

Embedders:
  - "bge" (default): BAAI/bge-small-en-v1.5 via sentence-transformers. Runs locally, free.
    Downloads ~130 MB the first time.
  - "tfidf": plain keyword matching (no model). Useful as a comparison: it can't know that
    "C. diff" means "Clostridioides difficile", while a semantic embedder usually can.

Vector search here is brute force: cosine similarity against every chunk with numpy.
With a few hundred chunks this is exact and instant; a vector database (Chroma, etc.)
does the same job at larger scale.
"""
import json
import math
import re
from collections import Counter
from pathlib import Path

import numpy as np

from chunking import build_chunks, embed_text

ROOT = Path(__file__).resolve().parent.parent
BGE_MODEL = "BAAI/bge-small-en-v1.5"
BGE_QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


class TfidfEmbedder:
    def fit(self, texts):
        docs = [self._tokens(t) for t in texts]
        df = Counter(w for d in docs for w in set(d))
        self.vocab = {w: i for i, w in enumerate(sorted(df))}
        self.idf = np.array([math.log((1 + len(docs)) / (1 + df[w])) + 1 for w in sorted(df)])
        return self

    def _tokens(self, text):
        return re.findall(r"[a-z0-9]+", text.lower())

    def encode(self, texts):
        out = np.zeros((len(texts), len(self.vocab)))
        for r, t in enumerate(texts):
            for w, n in Counter(self._tokens(t)).items():
                if w in self.vocab:
                    out[r, self.vocab[w]] = n
        out *= self.idf
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        return out / np.where(norms == 0, 1, norms)


def _bge():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(BGE_MODEL)


def index_dir(mode, embedder):
    return ROOT / "index" / f"{mode}_{embedder}"


def build_index(mode="section", embedder="bge"):
    chunks = build_chunks(mode)
    texts = [embed_text(c) for c in chunks]
    if embedder == "bge":
        vectors = _bge().encode(texts, normalize_embeddings=True, show_progress_bar=True)
    elif embedder == "tfidf":
        vectors = TfidfEmbedder().fit(texts).encode(texts)
    else:
        raise ValueError("embedder must be 'bge' or 'tfidf'")
    d = index_dir(mode, embedder)
    d.mkdir(parents=True, exist_ok=True)
    np.save(d / "vectors.npy", np.asarray(vectors, dtype=np.float32))
    (d / "chunks.json").write_text(json.dumps(chunks, indent=1), encoding="utf-8")
    return len(chunks)


class Retriever:
    def __init__(self, mode="section", embedder="bge"):
        d = index_dir(mode, embedder)
        if not (d / "vectors.npy").exists():
            raise SystemExit(f"No index at {d}. Run: python src/build_index.py --mode {mode} --embedder {embedder}")
        self.vectors = np.load(d / "vectors.npy")
        self.chunks = json.loads((d / "chunks.json").read_text(encoding="utf-8"))
        self.embedder = embedder
        if embedder == "bge":
            self.model = _bge()
        else:
            self.model = TfidfEmbedder().fit([embed_text(c) for c in self.chunks])

    def search(self, question, k=5):
        if self.embedder == "bge":
            q = self.model.encode([BGE_QUERY_PREFIX + question], normalize_embeddings=True)[0]
        else:
            q = self.model.encode([question])[0]
        scores = self.vectors @ q              # cosine similarity (all vectors are unit length)
        top = np.argsort(-scores)[:k]
        return [dict(self.chunks[i], score=float(scores[i]), rank=r + 1) for r, i in enumerate(top)]
