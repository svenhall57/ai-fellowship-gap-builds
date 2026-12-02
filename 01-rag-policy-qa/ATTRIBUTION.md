# Attribution — who did what

Required by the task: "record what the assistant built versus what Steve ran and checked."

## Built by Claude (AI assistant), Dec 1, 2026
- All code in `src/`: chunking (section and fixed modes), embedding and vector search, answer generation, test runner and retrieval scoring.
- `tests/expected_retrieval.json` (derived from Steve's evaluator key).
- README and this file.
- Synthetic policy drafts (Nov 30); HPR-CM-001 then substantially revised by Steve (17 edits).
- Retrieval of the six 42 CFR 482 sections from eCFR, verified by SHA-256 hash.

## Tested by Claude before handoff (mechanics only, NOT results)
- The chunker produces 392 section chunks / 151 fixed chunks, with no duplicate labels; every expected source section exists as a chunk.
- The full pipeline ran with the keyword (tfidf) embedder and `RAG_DRY_RUN=1` (no API calls). Retrieval scoring worked as intended (keyword retrieval: 5/12 section mode, 9/12 fixed mode).
- NOT tested by Claude: the bge embedding model (download blocked in Claude's workspace) and live Claude API answers (no key). Those runs are Steve's.

## Written by Steve Hall
- HPR-CM-001 revisions (§§4.1–10), design decisions on weekend coverage, verbal handoff, and monitoring.
- The 15-question test set and evaluator key (with AI editing help; reviewed by Claude, #5 replaced by a Claude-drafted question, #7 reworded).

## Run and checked by Steve
| Date | What Steve ran or checked | Result | Notes |
|---|---|---|---|
| Dec 1, 2026 | `python src/build_index.py` | 392 chunks indexed | First live run of the bge embedder |
| Dec 1, 2026 | `python src/run_tests.py` (section, bge) | Hit rate 10/12 reported; 9/12 corrected | Q15 scoring error (Claude's) identified during review |
| Dec 1, 2026 | Hand-scored all 15 answers against source text | RAG 12/15, citations 15/15, baseline 6/15 | Steve's judgments; Claude entered the marks after Steve confirmed |
| Dec 1, 2026 | Checked source text for Q1, Q3, Q9, Q10, Q13, Q15 while scoring | Citations accurate | Steve quoted the deciding source line for each |
| Dec 1, 2026 | `--mode fixed` re-run (after token-limit fix) | Hit rate 11/12; answers 13/15; citations 11/15 | Kept section chunking for citation precision |
| Dec 2, 2026 | Rehearsed the three demo questions | All three behaved as expected | Demo 3 uses the longer question so 42 CFR 482.13(h) is retrieved |

## Steve's findings
- Q7: the policy names the evaluator two ways (roles in §3, a department in §4.3.2); precision of the source caps the precision of the answer.
- Policy decisions deferred until after testing: adopt the 45 fall-risk threshold; align §4.3.2 with §3.
- Corpus gap: the visitation policy required by 42 CFR 482.13(h) is not in the collection.

## Concept explanations
- `CONCEPTS.md`: five explanations drafted with Claude; Steve reviewed, edited, or approved each (noted per concept).

## Fixes after handoff
- Dec 1, 2026: removed `temperature=0` from `src/answer.py`. anthropic SDK 2.16 rejects that argument (TypeError found by Steve's first live run). Effect: answers may vary slightly between runs; record this as a limitation.
- Dec 1, 2026: `src/answer.py` max_tokens raised from 400 to 4000 and truncation is now flagged ("[TRUNCATED: ...]" appended when stop_reason is max_tokens). Found by Steve's run 2 (fixed chunks): Q7 answer blank; Q3, Q10, Q15 cut mid-word. Run 1 RAG answers were complete; only the Q11 baseline was cut off. Run 2 must be re-run after this fix.
