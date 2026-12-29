"""Étape 3 : RAG = retrouver les bons passages, puis générer avec.

python rag.py "Où trouver le code PUK ?"
"""

import sys

from transformers import AutoModelForCausalLM, AutoTokenizer

from chunking import DOC, STRATEGIES
from search import dense, rank

LLM = "Qwen/Qwen3-4B"


def charger_chunks():
    return STRATEGIES["sections"](DOC.read_text(encoding="utf-8"))


def charger_llm():
    """Charge le modèle qui rédige. À faire une seule fois."""
    return AutoTokenizer.from_pretrained(LLM), AutoModelForCausalLM.from_pretrained(LLM)


def repondre(question, chunks, tok, model):
    """Cherche les 2 meilleurs passages, puis fait rédiger la réponse. Renvoie (passages, réponse)."""
    order, scores = rank(dense, chunks, [question])
    passages = []
    for i in order[0][:2]:
        passage = dict(chunks[i])
        passage["score"] = scores[0][i]
        passages.append(passage)
    context = "\n\n".join(p["text"] for p in passages)

    messages = [
        {
            "role": "system",
            "content": "Réponds en français, en 3 phrases maximum, à partir du contexte. "
            "Si la réponse ne figure vraiment pas dans le contexte, réponds : je ne sais pas.",
        },
        {"role": "user", "content": f"Contexte :\n{context}\n\nQuestion : {question}"},
    ]
    inputs = tok.apply_chat_template(
        messages,
        add_generation_prompt=True,
        return_tensors="pt",
        return_dict=True,
        enable_thinking=False,
    )
    out = model.generate(**inputs, max_new_tokens=300, do_sample=False)
    return passages, tok.decode(out[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True)


def main():
    question = sys.argv[1] if len(sys.argv) > 1 else "Où trouver le code PUK ?"
    tok, model = charger_llm()
    passages, answer = repondre(question, charger_chunks(), tok, model)
    print("--- contexte ---\n" + "\n\n".join(p["text"] for p in passages))
    print("\n--- réponse ---")
    print(answer)
    print("\nSources :", ", ".join(f'{p["section"]} ({p["score"]:.2f})' for p in passages))



if __name__ == "__main__":
    main()
