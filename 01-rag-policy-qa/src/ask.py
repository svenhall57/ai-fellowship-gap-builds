"""Ask one question and see every step (good for the 5-minute demo).
Usage:  python src/ask.py "How soon is the discharge planning evaluation due?"
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from answer import rag_answer  # noqa: E402
from retrieval import Retriever  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("question")
p.add_argument("--mode", default="section", choices=["section", "fixed"])
p.add_argument("--embedder", default="bge", choices=["bge", "tfidf"])
p.add_argument("--k", type=int, default=5)
a = p.parse_args()

hits = Retriever(a.mode, a.embedder).search(a.question, a.k)
print("\nRETRIEVED PASSAGES")
for h in hits:
    print(f"  {h['rank']}. {h['label']}  (similarity {h['score']:.3f})")
print("\nANSWER")
print(rag_answer(a.question, hits))
