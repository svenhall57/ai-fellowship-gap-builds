"""Step 4 of RAG: generation. Send the question plus retrieved passages to Claude.

Requires the ANTHROPIC_API_KEY environment variable. Never paste the key into code or chat.
Set RAG_DRY_RUN=1 to skip the API (returns a placeholder) for testing the pipeline offline.
"""
import os

MODEL = os.environ.get("RAG_MODEL", "claude-sonnet-5-5")
MAX_TOKENS = int(os.environ.get("RAG_MAX_TOKENS", "4000"))  # room for internal reasoning plus the answer

RAG_SYSTEM = """You answer hospital staff questions using ONLY the numbered source passages provided.
Rules:
1. Cite the source label in square brackets after every factual statement, e.g. [HPR-CM-001 §4.3.2].
2. If the passages do not contain the answer, reply "Not found in the provided documents." You may add one sentence naming the closest related topic the passages do cover, but never guess the missing fact.
3. If passages give different values for the same requirement, state each value with its citation and say the sources conflict. Do not choose one.
4. When both appear, distinguish federal regulation (42 CFR) from hospital policy (HPR).
5. Answer in 1-4 sentences."""

BASELINE_SYSTEM = """Answer the hospital staff question from your general knowledge only.
If the answer depends on a specific facility's policy you do not have, say so. Answer in 1-4 sentences."""


def _client():
    import anthropic
    return anthropic.Anthropic()


def format_passages(passages):
    return "\n\n".join(f"[{i}] {p['label']}\n{p['text']}" for i, p in enumerate(passages, 1))


def _call(system, user):
    if os.environ.get("RAG_DRY_RUN") == "1":
        return "[DRY RUN: no API call made]"
    msg = _client().messages.create(model=MODEL, max_tokens=MAX_TOKENS,
                                    system=system, messages=[{"role": "user", "content": user}])
    text = "".join(b.text for b in msg.content if b.type == "text").strip()
    if msg.stop_reason == "max_tokens":
        # Never let a cut-off answer pass silently: it would be scored as a wrong answer.
        text += f" [TRUNCATED: hit the {MAX_TOKENS}-token limit]"
    return text


def rag_answer(question, passages):
    return _call(RAG_SYSTEM, f"Source passages:\n\n{format_passages(passages)}\n\nQuestion: {question}")


def baseline_answer(question):
    return _call(BASELINE_SYSTEM, question)
