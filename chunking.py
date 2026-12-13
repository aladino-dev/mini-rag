"""Étape 1 : découper les documents en morceaux (chunks)."""
import re
from pathlib import Path

DOC = Path(__file__).parent / "data" / "procedures.md"


def chunk_fixed(text, size=300, overlap=60):
    """Taille fixe en caractères, avec recouvrement."""
    if not 0 <= overlap < size:
        raise ValueError("il faut 0 <= overlap < size")
    out = []
    for start in range(0, len(text), size - overlap):
        out.append({"section": None, "text": text[start:start + size]})
        if start + size >= len(text):
            break
    return out


def chunk_sections(text):
    """Un chunk par section Markdown : le découpage suit la structure."""
    out = []
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        title, body = block.split("\n", 1)
        out.append({"section": title.strip(), "text": f"{title.strip()}. {body.strip()}"})
    return out


def chunk_sentences(text, n=2, overlap=1):
    """Fenêtre de n phrases, sans traverser les sections, titre répété en tête."""
    if not 0 <= overlap < n:
        raise ValueError("il faut 0 <= overlap < n")
    out = []
    for sec in chunk_sections(text):
        title = sec["section"]
        sents = re.split(r"(?<=[.!?])\s+", sec["text"][len(title) + 2:])
        for i in range(0, len(sents), n - overlap):
            out.append({"section": title, "text": f"{title}. {' '.join(sents[i:i + n])}"})
            if i + n >= len(sents):
                break
    return out


STRATEGIES = {"fixe": chunk_fixed, "sections": chunk_sections, "phrases": chunk_sentences}

if __name__ == "__main__":
    text = DOC.read_text(encoding="utf-8")
    for name, fn in STRATEGIES.items():
        chunks = fn(text)
        avg = sum(len(c["text"]) for c in chunks) // len(chunks)
        print(f"\n=== {name} : {len(chunks)} chunks, {avg} caractères en moyenne ===")
        for c in chunks[:3]:
            print(" -", c["text"][:110].replace("\n", " "), "...")
