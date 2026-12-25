"""Étape 3 : RAG = retrouver les bons passages, puis générer avec.

python rag.py "Où trouver le code PUK ?"
"""

import sys

from transformers import AutoModelForCausalLM, AutoTokenizer

from chunking import DOC, STRATEGIES
from search import dense, rank

LLM = "Qwen/Qwen3-4B"


def main():
    question = sys.argv[1] if len(sys.argv) > 1 else "Où trouver le code PUK ?"
    chunks = STRATEGIES["sections"](DOC.read_text(encoding="utf-8"))
    order, _ = rank(dense, chunks, [question])
    context = "\n\n".join(chunks[i]["text"] for i in order[0][:1])

    messages = [
        {
            "role": "system",
            "content": "Réponds en français à partir du contexte. "
            "Si la réponse ne figure vraiment pas dans le contexte, réponds : je ne sais pas.",
        },
        {"role": "user", "content": f"Contexte :\n{context}\n\nQuestion : {question}"},
    ]
    tok = AutoTokenizer.from_pretrained(LLM)
    model = AutoModelForCausalLM.from_pretrained(LLM)
    inputs = tok.apply_chat_template(
        messages,
        add_generation_prompt=True,
        return_tensors="pt",
        return_dict=True,
        enable_thinking=False,
    )
    out = model.generate(**inputs, max_new_tokens=150, do_sample=False)
    print("--- contexte ---\n" + context)
    print("\n--- réponse ---")
    print(tok.decode(out[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True))


if __name__ == "__main__":
    main()
