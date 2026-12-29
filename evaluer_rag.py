"""Évalue le RAG : pose toutes les questions de data/test_rag.json en un seul lancement.

python evaluer_rag.py

Le modèle n'est chargé qu'une fois. Le script n'attribue pas de note : c'est à vous
de comparer chaque réponse à la réponse attendue (Juste, Incomplet, Faux, Refus).
"""

import json
import time

from chunking import DOC
from rag import charger_chunks, charger_llm, repondre

TESTS = DOC.parent / "test_rag.json"


def main():
    tests = json.loads(TESTS.read_text(encoding="utf-8"))
    chunks = charger_chunks()
    tok, model = charger_llm()

    debut = time.time()
    for n, t in enumerate(tests, 1):
        passages, reponse = repondre(t["q"], chunks, tok, model)
        print(f"\n[{n}/{len(tests)}] ({t['type']}) {t['q']}")
        print("  contexte :", " + ".join(f'{p["section"]} ({p["score"]:.2f})' for p in passages))       
        print("  attendu  :", t["attendu"])
        print("  réponse  :", " ".join(reponse.split()))
    print(f"\n{len(tests)} questions en {time.time() - debut:.0f} s")


if __name__ == "__main__":
    main()
