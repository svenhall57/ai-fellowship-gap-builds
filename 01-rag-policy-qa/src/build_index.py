"""Build the vector index.  Usage:  python src/build_index.py --mode section --embedder bge"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from retrieval import build_index  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--mode", default="section", choices=["section", "fixed"])
p.add_argument("--embedder", default="bge", choices=["bge", "tfidf"])
a = p.parse_args()
n = build_index(a.mode, a.embedder)
print(f"Indexed {n} chunks (mode={a.mode}, embedder={a.embedder}).")
