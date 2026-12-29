"""Étape 2 : embeddings, recherche par similarité et évaluation.

python search.py                      # compare les découpages et les méthodes
python search.py "ma box clignote"    # cherche une question
python search.py --sans-modele        # TF-IDF seul, rien à télécharger
"""
import json
import re
import sys
from collections import Counter

import numpy as np

from chunking import DOC, STRATEGIES

MODEL = "intfloat/multilingual-e5-small"


def tfidf(docs, queries):
    """Référence sans IA : on compare les mots écrits, pas le sens."""
    tok = lambda s: re.findall(r"\w+", s.lower())
    vocab = {w: i for i, w in enumerate(sorted({w for d in docs for w in tok(d)}))}
    df = Counter(w for d in docs for w in set(tok(d)))

    def vec(s):
        v = np.zeros(len(vocab))
        for w, n in Counter(tok(s)).items():
            if w in vocab:
                v[vocab[w]] = n * (np.log((1 + len(docs)) / (1 + df[w])) + 1)
        return v / (np.linalg.norm(v) or 1)

    return np.array([vec(d) for d in docs]), np.array([vec(q) for q in queries])


_model = None


def dense(docs, queries):
    """Embeddings : chaque texte devient un vecteur qui représente son sens."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(MODEL)
    enc = lambda xs, p: _model.encode([p + x for x in xs], normalize_embeddings=True)
    # Les modèles E5 attendent ces préfixes.
    return enc(docs, "passage: "), enc(queries, "query: ")


def mixte(docs, queries, poids=0.5):
    """Recherche mixte : mots (TF-IDF) et sens (embeddings) en un seul score.

    On colle les deux vecteurs bout à bout, chacun pondéré par la racine de son poids.
    Le produit scalaire donne alors : poids * cosinus_mots + (1 - poids) * cosinus_sens.
    """
    dm, qm = tfidf(docs, queries)
    ds, qs = dense(docs, queries)
    a, b = np.sqrt(poids), np.sqrt(1 - poids)
    return np.hstack([a * dm, b * ds]), np.hstack([a * qm, b * qs])


def rank(method, chunks, queries):
    d, q = method([c["text"] for c in chunks], queries)
    scores = q @ d.T  # vecteurs normalisés : produit scalaire = similarité cosinus
    return np.argsort(-scores, axis=1), scores


def main():
    args = [a for a in sys.argv[1:] if a != "--sans-modele"]
    methods = {"tfidf": tfidf}
    if "--sans-modele" not in sys.argv:
        methods["embeddings"] = dense
        methods["mixte"] = mixte
    text = DOC.read_text(encoding="utf-8")

    if args:
        chunks = STRATEGIES["phrases"](text)
        name, method = list(methods.items())[-1]
        order, scores = rank(method, chunks, [args[0]])
        for i in order[0][:3]:
            print(f"{scores[0][i]:.3f}  {chunks[i]['text'][:160]}")
        return

    qs = json.loads((DOC.parent / "questions.json").read_text(encoding="utf-8"))
    print(f"{'découpage':10} {'méthode':11} hit@1  hit@3")
    for sname, fn in STRATEGIES.items():
        chunks = fn(text)
        # Le découpage fixe n'a pas de section : on lui attribue celle où il commence.
        if sname == "fixe":
            titles = [(m.start(), m.group(1)) for m in re.finditer(r"^## (.+)$", text, re.M)]
            step = 300 - 60
            for i, c in enumerate(chunks):
                mid = i * step + len(c["text"]) // 2
                c["section"] = next((t for p, t in reversed(titles) if p <= mid), None)
        for mname, method in methods.items():
            order, _ = rank(method, chunks, [x["q"] for x in qs])
            hits = [
                sum(x["section"] in [chunks[i]["section"] for i in o[:k]] for x, o in zip(qs, order)) / len(qs)
                for k in (1, 3)
            ]
            print(f"{sname:10} {mname:11} {hits[0]:5.0%}  {hits[1]:5.0%}")


if __name__ == "__main__":
    main()
