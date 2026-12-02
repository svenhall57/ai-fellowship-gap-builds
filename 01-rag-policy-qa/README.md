# Policy Q&A with Retrieval-Augmented Generation (RAG)

A small, fully transparent RAG system that answers hospital staff questions from 12 documents (6 fictional Harbor Point Regional Hospital policies and 6 sections of 42 CFR Part 482) and cites the passage behind every answer.

Fellowship gap build 1 of 6. Public or synthetic data only: no PHI, no real employer data.

## Summary of results

On a 15-question test written before the system was built:

| Measure | No documents (baseline) | Section chunks (chosen) | Fixed 120-word chunks |
|---|---|---|---|
| Answers correct (of 15) | 6 | **12** | 13 |
| Citations accurate (of 15) | n/a | **15** | 11 |
| Right passage retrieved (of 12) | n/a | 9 | 11 |
| "Not found" handled correctly (of 3) | 0 (guessed) | 3 | 3 |
| Conflicts flagged with both sources (of 2) | 0 | 2 | 2 |

**Key findings**

1. **The documents doubled accuracy (6 → 12).** The gain is almost entirely on the hospital's own rules (for example, the 24-hour discharge summary deadline and the 30-minute fall notification). Without documents, the model knew CMS rules but not local policy.
2. **Retrieval was the bottleneck, not generation.** All three errors with section chunks (Q7, Q11, Q15) happened because the right passage was not retrieved. When the right passage was retrieved, the answer was correct, and the system never invented an answer: it said "not found."
3. **Fixed chunks found more but cited worse.** One more correct answer, but four wrong citations (for example, §3.2 cited for a rule in §3.1), because each fixed chunk spans several sections. For policy questions, citation precision matters more, so section chunking was kept.
4. **RAG is only as precise as the source policy.** Q7 asked who performs the discharge planning evaluation. The policy's definitions name roles (case manager, social worker); the rule section names a department (Case Management). The answer reflected that inconsistency in both runs.

## How it works

| Step | What happens | File |
|---|---|---|
| 1. Chunk | Split each document into citable pieces (policy subsection or regulation paragraph) | `src/chunking.py` |
| 2. Embed | Turn each chunk into a vector with a local model (BAAI/bge-small-en-v1.5) | `src/retrieval.py` |
| 3. Retrieve | Find the 5 chunks closest to the question (cosine similarity) | `src/retrieval.py` |
| 4. Generate | Claude answers using only those chunks and cites each one | `src/answer.py` |
| 5. Evaluate | Score retrieval against the test set, compare with no retrieval | `src/run_tests.py` |

In plain terms: a **librarian** (steps 1–3) finds the five most relevant passages, and a **writer** (step 4) answers using only those passages. If an answer is wrong, check first whether the right passage was retrieved. That tells you which half failed.

The similarity scores shown by `ask.py` are **not percentages**. They only rank passages. With this model, real matches score about 0.65–0.85; unrelated passages still score around 0.6.

## Results in detail

### Test design

- 15 questions written before building (`tests/test_set.csv`): 10 answerable, 3 not in the documents, 2 where the policies deliberately conflict.
- Expected sources for each question are in `tests/expected_retrieval.json`.
- **Retrieval hit rate is reported out of 12**, not 15: the 3 out-of-corpus questions have no correct passage, so they are scored separately on whether the answer says "not found." This is a deliberate deviation from the original task wording.
- A conflict question counts as a retrieval hit only if **both** conflicting passages are retrieved, and as a correct answer only if it states both values, cites both sources, and flags the conflict.
- Answers were scored by hand against the source text (Y/N for answer, citation, and baseline). A hedged guess ("many hospitals do X, check your policy") was scored as wrong.

### Section chunks (run 1, Dec 1, 2026)

- Retrieval: the script reported **10 of 12**; the correct figure is **9 of 12**. Q15 was counted as a hit because §3.4 was listed as an acceptable source, but the deadline is in §3.1, which was not retrieved. Both figures are reported rather than changing the scoring after the fact.
- Answers: **12 of 15**; citations: **15 of 15**; baseline: **6 of 15**.

| Q | Failure | Cause |
|---|---|---|
| 7 | Omitted "social worker" from who performs the evaluation | §3 definitions not retrieved; policy names roles and a department inconsistently |
| 11 | Said "not found" instead of "no fixed hours; timely basis" | 42 CFR 482.43(a)(1) not retrieved |
| 15 | Said "not found" instead of "before the end of the shift" | §3.1 not retrieved |
| 2 | (Correct "not found") | Corpus gap: the hospital's visitation policy is not in the collection, although 42 CFR 482.13(h) requires one |

### Fixed 120-word chunks (run 2, Dec 1, 2026)

- Retrieval **11 of 12**, answers **13 of 15**, citations **11 of 15**.
- Fixed Q11 and Q15; broke Q14 (NUR-022 §8, only 16 words, shared a window with unrelated text). Q7 still failed: §3 was retrieved, but the window cut §4.3.2 in half.
- Four citations named the wrong subsection (Q4, Q5, Q12, Q15) because chunk labels covered ranges such as "§5.1 … §5.3."
- The comparison favors fixed chunks somewhat: five fixed chunks cover about 600 words, five section chunks about 200, and a fixed chunk counts as a hit if any section it spans matches.

Scored results: `results/` (`run1_section_bge_SCORED.csv`, `run2_fixed_bge_SCORED.csv`).

## Setup on Windows (one time)

All commands go in **PowerShell**.

**1. Check Python.**
```powershell
python --version
```
You need Python 3.11 to 3.14. If the command fails or shows an older version, install Python 3.13 or 3.14 from python.org and tick **"Add python.exe to PATH"** during installation. Then close and reopen PowerShell.

**2. Unzip this project** and go to its folder (quotes are needed if the path has spaces):
```powershell
cd "C:\path\to\rag_project"
```

**3. Create and activate a virtual environment** (keeps these packages separate from the rest of your system):
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```
If PowerShell says running scripts is disabled, run this once, then retry the activate line:
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
Success check: your prompt now starts with `(.venv)`.

**4. Install packages** (several minutes; downloads PyTorch):
```powershell
pip install -r requirements.txt
```

**5. Set your Anthropic API key** for this PowerShell session. Create a key at console.anthropic.com (it needs a few dollars of credit; Claude subscriptions do not cover API use). **Never paste the key into chat, code, or this README.** These lines keep the key hidden on screen and out of your command history:
```powershell
$secure = Read-Host "Paste API key" -AsSecureString
$env:ANTHROPIC_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure))
```
Check it (shows only the length): `"Length: $($env:ANTHROPIC_API_KEY.Length)"` should be about 100 or more. Repeat this step each time you open a new PowerShell window.

## Run it

**Build the index** (first run downloads the ~130 MB embedding model):
```powershell
python src/build_index.py
```
Expected: `Indexed 392 chunks (mode=section, embedder=bge).`

**Ask one question:**
```powershell
python src/ask.py "How soon is the discharge planning evaluation due?"
```
Expected: 5 retrieved passages with similarity scores, then an answer citing HPR-CM-001 §4.3.2.

**Run the full test set:**
```powershell
python src/run_tests.py
```
Creates `results\run_section_bge_<time>.csv` and `.md`. The `.md` shows the retrieval hit rate out of 12. Open the CSV in Excel and fill in `rag_correct`, `citations_correct`, `baseline_correct`, and `failure_cause`.

**Chunking experiment:**
```powershell
python src/build_index.py --mode fixed
python src/run_tests.py --mode fixed --no-baseline
```

**Optional keyword comparison** (no AI embedding, so it can't connect "C. diff" with "Clostridioides difficile"):
```powershell
python src/build_index.py --embedder tfidf
python src/run_tests.py --embedder tfidf --no-baseline
```

## Demo questions

```powershell
python src/ask.py "A patient fell on the unit. How quickly do we need to let the provider know?"
python src/ask.py "The discharge summary is signed. How long do we have to send the finalized copy to the receiving provider?"
python src/ask.py "A family is coming to see a patient tonight. What time do visiting hours end?"
```
Expected: (1) within 30 minutes, citing HPR-NUR-014 §5.1; (2) a flagged conflict, 24 hours vs 72 hours, both policies cited; (3) "not found," pointing to visitation rights in 42 CFR 482.13(h).

## Limitations

- Fictional policies drafted for testing; the conflicts in them are planted on purpose.
- 12 documents and 15 questions: too small to generalize from. One question moves a score by about 7 percentage points.
- The baseline score depends on the rule that a hedged guess counts as wrong.
- Question wording changes what gets retrieved (for example, a shorter visiting-hours question did not retrieve 42 CFR 482.13(h)).
- Answers are not fixed-seed: re-running the test set can produce slightly different wording.
- Answer correctness is judged by one person (the author).
- Brute-force vector search is fine for hundreds of chunks, not millions.
- The CFR parser assumes the paragraph patterns in these six sections.

## Next steps

- **Retrieval:** test section chunks with top-8 retrieval, hybrid keyword + semantic search, or definitions attached to the sections that use them.
- **Policy fixes (to make after testing, so the planted conflicts stay valid):** align HPR-CM-001 §4.3.2 with its §3 definitions and define "designated qualified coverage"; adopt the 45 fall-risk threshold in HPR-NUR-022 §3.3.
- **Corpus:** add a facilities or visitor information document so questions like visiting hours and parking have real answers.

## Attribution

See `ATTRIBUTION.md`.
