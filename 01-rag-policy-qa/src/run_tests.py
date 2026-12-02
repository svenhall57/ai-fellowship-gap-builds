"""Run the 15-question test set and score retrieval.

Usage:
  python src/run_tests.py                      # section chunks, bge embedder, with baseline
  python src/run_tests.py --mode fixed         # after the chunking change
  python src/run_tests.py --no-baseline        # skip the no-retrieval comparison

Output (results/ folder):
  run_<mode>_<embedder>_<timestamp>.csv  - one row per question; YOU fill in the *_correct columns
  run_<mode>_<embedder>_<timestamp>.md   - summary: retrieval hit rate out of 12, misses, rank of first hit

Retrieval is scored automatically. Answer correctness is scored by you, by hand, against
tests/test_set.csv (expected_answer column). That is the independent check the task requires.
"""
import argparse
import csv
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from answer import MODEL, baseline_answer, rag_answer  # noqa: E402
from retrieval import Retriever  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def matches(retrieved_label, expected):
    if retrieved_label == expected:
        return True
    if retrieved_label.startswith(expected):
        return retrieved_label[len(expected)] in "(.  "   # sub-paragraph or sub-section
    return False


def score(groups, hits):
    labels = [l for h in hits for l in h["labels"]]
    group_ok, first_rank = [], None
    for g in groups:
        ok = False
        for h in hits:
            if any(matches(l, e) for l in h["labels"] for e in g):
                ok = True
                first_rank = h["rank"] if first_rank is None else min(first_rank, h["rank"])
                break
        group_ok.append(ok)
    return all(group_ok), group_ok, first_rank, labels


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mode", default="section", choices=["section", "fixed"])
    p.add_argument("--embedder", default="bge", choices=["bge", "tfidf"])
    p.add_argument("--k", type=int, default=5)
    p.add_argument("--no-baseline", action="store_true")
    a = p.parse_args()

    questions = list(csv.DictReader(open(ROOT / "tests" / "test_set.csv", encoding="utf-8")))
    expected = json.loads((ROOT / "tests" / "expected_retrieval.json").read_text(encoding="utf-8"))
    retriever = Retriever(a.mode, a.embedder)

    rows, scored, hit_count, misses = [], 0, 0, []
    for q in questions:
        qid = q["id"]
        hits = retriever.search(q["question"], a.k)
        groups = expected[qid]
        if groups:
            hit, group_ok, first_rank, labels = score(groups, hits)
            scored += 1
            hit_count += hit
            if not hit:
                missing = [g for g, ok in zip(groups, group_ok) if not ok]
                misses.append((qid, missing))
            hit_text = "HIT" if hit else ("PARTIAL" if any(group_ok) else "MISS")
        else:
            hit_text, first_rank = "n/a (out of corpus)", None
        print(f"Q{qid:>2}  {hit_text:20}  top: {hits[0]['label']}")
        rows.append({
            "id": qid, "type": q["type"], "question": q["question"],
            "expected_answer": q["expected_answer"], "expected_sources": q["primary_source"],
            "retrieval": hit_text, "first_hit_rank": first_rank or "",
            "retrieved": " | ".join(f"{h['rank']}:{h['label']} ({h['score']:.2f})" for h in hits),
            "rag_answer": rag_answer(q["question"], hits),
            "baseline_answer": "" if a.no_baseline else baseline_answer(q["question"]),
            "rag_correct (Y/N)": "", "citations_correct (Y/N)": "",
            "baseline_correct (Y/N)": "", "failure_cause": "",
        })

    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    out = ROOT / "results" / f"run_{a.mode}_{a.embedder}_{stamp}"
    out.parent.mkdir(exist_ok=True)
    with open(f"{out}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    summary = [f"# Test run: mode={a.mode}, embedder={a.embedder}, top-k={a.k}, model={MODEL}",
               f"Run at {datetime.now():%Y-%m-%d %H:%M}", "",
               f"**Retrieval hit rate: {hit_count} / {scored}** (answerable + conflict questions; "
               "conflicts count only if both passages are retrieved)", "",
               "Misses (expected groups not found in top-k):"]
    summary += [f"- Q{qid}: missing {m}" for qid, m in misses] or ["- none"]
    summary += ["", "Answer correctness, citation accuracy, out-of-corpus handling (3 questions), and the "
                "baseline comparison are scored by hand in the CSV."]
    Path(f"{out}.md").write_text("\n".join(summary), encoding="utf-8")
    print(f"\nRetrieval hit rate: {hit_count}/{scored}")
    print(f"Saved {out}.csv and {out}.md")


if __name__ == "__main__":
    main()
