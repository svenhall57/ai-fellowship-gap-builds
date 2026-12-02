"""Step 1 of RAG: split documents into chunks, each tagged with a citable label.

Two strategies, so you can compare them (task requirement: re-run after a chunking change):
  - "section": one chunk per numbered policy subsection or regulation paragraph.
  - "fixed":   fixed-size word windows with overlap, ignoring document structure.
"""
import re
from pathlib import Path

CORPUS_DIR = Path(__file__).resolve().parent.parent / "corpus"
ROMAN = {"i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x",
         "xi", "xii", "xiii", "xiv", "xv", "xvi"}
LEVELS = ["letter", "num", "roman", "upper"]  # CFR paragraph hierarchy: (a)(1)(i)(A)


def load_documents():
    """Return a list of (doc_id, title, kind, text) for every .md file in corpus/."""
    docs = []
    for path in sorted(CORPUS_DIR.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        if path.name.startswith("HPR-"):
            doc_id = re.match(r"(HPR-[A-Z]+-\d+)", path.name).group(1)
            m = re.search(r"^## (.+)$", text, re.M)
            docs.append((doc_id, m.group(1).strip() if m else doc_id, "hpr", text))
        else:
            m = re.match(r"42CFR_(\d+)_(\d+)", path.name)
            doc_id = f"42 CFR {m.group(1)}.{m.group(2)}"
            title = text.splitlines()[0].lstrip("# ").strip()
            docs.append((doc_id, title, "cms", text))
    return docs


# ---------- Hospital policies: split on numbered headings and subsections ----------

def parse_hpr(doc_id, text):
    sections, cur, heading = [], None, ""

    def start(label, head, first_line=""):
        nonlocal cur
        cur = {"label": label, "heading": head, "lines": [first_line] if first_line else []}
        sections.append(cur)

    start("header", "Policy information")
    for line in text.splitlines():
        h = re.match(r"^#{3,4}\s+(\d+(?:\.\d+)*)\.?\s+(.*)$", line)      # "### 5. Title" / "#### 4.3 Title"
        if h:
            heading = h.group(2).strip()
            start("§" + h.group(1), heading)
            continue
        s = re.match(r"^(\d+\.\d+(?:\.\d+)?)\s+(.*)$", line)             # "4.3.2 **Evaluation...**"
        if s:
            start("§" + s.group(1), heading, s.group(2))
            continue
        cur["lines"].append(line)

    units = []
    for s in sections:
        body = "\n".join(s["lines"]).replace("**", "").strip()
        if body:
            units.append({"doc": doc_id, "label": f"{doc_id} {s['label']}",
                          "heading": s["heading"], "text": body})
    return units


# ---------- CFR sections: split on paragraph markers (a)(1)(i)(A) ----------

def _marker_type(m, path):
    if m.isdigit():
        return "num"
    if m.isupper():
        return "upper"
    if m in ROMAN and "num" in path:
        return "roman"
    return "letter"


def _set_level(path, mtype, m):
    path[mtype] = m
    for lower in LEVELS[LEVELS.index(mtype) + 1:]:
        path.pop(lower, None)


def parse_cms(doc_id, text):
    body = text.split("\n---\n", 1)[1] if "\n---\n" in text else text
    paras = [p.strip() for p in body.split("\n\n") if p.strip()]
    path, units, leadins = {}, [], {}
    for p in paras:
        m = re.match(r"^\((\w+)\)\s*", p)
        if m:
            t = _marker_type(m.group(1), path)
            _set_level(path, t, m.group(1))
            # A second marker on the same line, e.g. "(a) Standard: Notice of rights. (1) A hospital..."
            m2 = re.search(r"(?:\.|—)\s*\(([0-9]+|[ivx]+|[A-Z])\)\s", p[:160])
            if m2:
                t2 = _marker_type(m2.group(1), path)
                if LEVELS.index(t2) > LEVELS.index(t):
                    _set_level(path, t2, m2.group(1))
        cite = "".join(f"({path[l]})" for l in LEVELS if l in path)
        label = f"{doc_id}{cite}" if cite else f"{doc_id} (introduction)"
        # Short paragraphs like "(ii) Admitting diagnosis." are meaningless alone,
        # so prepend the lead-in sentence of each parent paragraph as context.
        context = []
        for i in range(1, len(cite.split(")(")) if cite else 0):
            parent = f"{doc_id}" + "".join(f"({path[l]})" for l in LEVELS[:i] if l in path)
            if parent in leadins:
                context.append(leadins[parent])
        leadins[label] = p[:200]
        units.append({"doc": doc_id, "label": label, "heading": "",
                      "text": p, "context": " … ".join(context)})
    return units


# ---------- Build chunks ----------

def section_units():
    units = []
    for doc_id, title, kind, text in load_documents():
        parsed = parse_hpr(doc_id, text) if kind == "hpr" else parse_cms(doc_id, text)
        for u in parsed:
            u["title"] = title
        units.extend(parsed)
    return units


def embed_text(chunk):
    """The text actually embedded: document title + label + any parent context + passage."""
    parts = [chunk["title"], chunk["label"]]
    if chunk.get("heading"):
        parts.append(chunk["heading"])
    if chunk.get("context"):
        parts.append("Context: " + chunk["context"])
    parts.append(chunk["text"])
    return "\n".join(parts)


def build_chunks(mode="section", window=120, overlap=30):
    units = section_units()
    if mode == "section":
        for u in units:
            u["labels"] = [u["label"]]
        return units
    if mode != "fixed":
        raise ValueError("mode must be 'section' or 'fixed'")
    # Fixed windows: flatten each document to words, remember which section each word came from.
    chunks, by_doc = [], {}
    for u in units:
        by_doc.setdefault(u["doc"], []).append(u)
    for doc_id, doc_units in by_doc.items():
        words = []
        for u in doc_units:
            words += [(w, u["label"]) for w in u["text"].split()]
        step = window - overlap
        for start in range(0, max(len(words) - overlap, 1), step):
            piece = words[start:start + window]
            labels = list(dict.fromkeys(lbl for _, lbl in piece))
            chunks.append({"doc": doc_id, "title": doc_units[0]["title"], "heading": "",
                           "label": labels[0] if len(labels) == 1 else f"{labels[0]} … {labels[-1]}",
                           "labels": labels, "text": " ".join(w for w, _ in piece)})
    return chunks


if __name__ == "__main__":
    import sys
    mode = sys.argv[1] if len(sys.argv) > 1 else "section"
    chunks = build_chunks(mode)
    print(f"{len(chunks)} chunks ({mode} mode)")
    for c in chunks:
        print(f"  {c['label'][:70]:70}  {len(c['text'].split()):4} words")
