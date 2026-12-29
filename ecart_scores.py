import json
from chunking import DOC
from rag import charger_chunks
from search import dense, rank

TESTS = DOC.parent / "test_rag.json"

tests = json.loads(TESTS.read_text(encoding="utf-8"))
chunks = charger_chunks()
lignes = []
for t in tests:
    order, scores = rank(dense, chunks, [t["q"]])
    premier = scores[0][order[0][0]]
    deuxieme = scores[0][order[0][1]]
    ecart = premier - deuxieme
    lignes.append((ecart, t["type"], t["q"]))

lignes.sort()
for ecart, type_q, question in lignes:
    print(f"{type_q:14} {ecart:.3f}  {question}")