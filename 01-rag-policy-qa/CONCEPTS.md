# RAG Concepts — Explained (Fellowship gap 1)

Attribution: drafted with Claude as worked examples; Steve reviewed, edited or approved each, as noted.

## 1. Retrieval vs generation
*(Claude's worked example; Steve reviewed and confirmed it matches his understanding, Dec 1, 2026)*

The system has two jobs: first it **finds** the policy passages most related to the question, then it **writes** an answer using only those passages. When an answer is wrong, I can tell which job failed by checking whether the right passage was among the ones it found. If it wasn't, the finding step failed. If it was and the answer was still wrong, the writing step failed. In my test, Q7 failed both ways. In run 1 the definitions section wasn't found, so the answer missed "social worker." In run 2 it was found, but the writing still missed it. And the policy itself names the role two different ways, so sometimes the problem is the source document, not the system.

## 2. Chunking
*(Steve's explanation, tightened by Claude; Steve approved, Dec 1, 2026)*

Chunking means splitting documents into smaller pieces the system can search and hand over. It works best when the pieces follow natural topic breaks, the way our minds already group things into paragraphs and topics. A policy's numbered sections are those breaks. When chunks ignore them, they feel unnatural and lose context: in my run 2, 120-word chunks cut §4.3.2 in half, and the answer came out incomplete. The trade-off is that bigger chunks catch more but point less precisely; smaller, topic-based chunks point exactly to the rule.

## 3. Embeddings
*(Steve's insight — meaning comes from how people use words — tightened by Claude; Steve approved, Dec 1, 2026)*

Embeddings turn each passage into a "meaning fingerprint" (a list of numbers) so the system can match on meaning instead of spelling. Meaning comes from how people use words: healthcare culture decided to say "C. diff," and because "C. diff" and "*Clostridioides difficile*" show up in the same situations, the model learned they mean the same thing. In my test, a question saying "C. diff" found the policy that spells out *Clostridioides difficile*, ranked first. A keyword search, which matches exact spelling, missed it.

## 4. Vector search
*(Claude's draft from discussion; Steve approved, Dec 1, 2026)*

Vector search ranks passages by topic similarity to the question. It does not check which passage answers the question. In my test, the monitoring section ranked first and the actual rule ranked third; the writing step picked the rule and answered correctly. That's why the system hands over the top 5 passages, not just the top 1.

## 5. Citations
*(Claude's draft from discussion; Steve approved, Dec 1, 2026)*

Citations name the exact policy section behind each statement, so staff can check the answer themselves. A wrong citation sends staff to the wrong rule, even when the answer is right. In my test, section-based chunks gave 15 of 15 correct citations; fixed-size chunks gave 11 of 15, because their labels covered a range of sections and the system guessed the wrong one. In healthcare, the citation matters as much as the answer, the same way a surveyor wants the evidence, not just the claim.
