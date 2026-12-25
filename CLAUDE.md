# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A French-language learning project: chunking, embeddings, RAG and LoRA on a fictional telecom operator's support procedures. Comments, docstrings, console output, data and commit messages are in French.

`formation.md` (may be untracked) is the learner's weekly plan, with written questions to answer about the results. It sets these rules:

- All data is invented. Never add company or customer data.
- One commit per step, with a clear message.
- Review the content before any push to GitHub; the repository is private at first.

## Commands

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python chunking.py                      # compare chunking strategies (stdlib only)
python search.py --sans-modele          # hit@1 / hit@3 with TF-IDF, no model download
python search.py                        # TF-IDF and embeddings
python search.py "ma box clignote"      # top 3 chunks for one question (add --sans-modele for TF-IDF)
python rag.py "Où trouver le code PUK ?"
python evaluer_rag.py                   # asks the 12 questions of data/test_rag.json (about 3 min); grading is manual
python finetune.py --rapide             # 20 training steps, smoke test
python finetune.py                      # 250 steps
```

There is no build, linter or test suite. Verify changes by running the script concerned. Models download from Hugging Face on first run.

## Architecture

The scripts form a pipeline, each importing from the one before:

- `chunking.py` defines `DOC` (`data/procedures.md`) and `STRATEGIES`. Every chunk is a `{"section", "text"}` dict.
- `search.py` provides the two retrievers, `tfidf` and `dense`, which share the signature `(docs, queries) -> (doc_vectors, query_vectors)` and return normalized vectors, so `rank` uses a dot product as cosine similarity. It also runs the evaluation.
- `rag.py` uses `dense` retrieval over the `sections` strategy and passes the text of the top 2 chunks (`[:2]`) to Qwen3-4B, with `enable_thinking=False` and `max_new_tokens=300`. Qwen3-4B is about 8 GB to download; Qwen3-0.6B (about 1.5 GB) refuses to answer most questions even when the context contains the answer. `test-rag.md` records the comparison. The logic lives in `charger_llm()` and `repondre()`, which `evaluer_rag.py` reuses to load the model once.
- `finetune.py` is independent of retrieval: it trains a LoRA adapter on SmolLM2-135M-Instruct to turn a customer message into JSON `{categorie, priorite}`, and evaluates on `data/test.jsonl` before and after.

## Things that are easy to break

- A retrieval hit is an exact string match between `section` in `data/questions.json` and a `##` heading in `data/procedures.md`. Change them together.
- Fixed-size chunks carry no section, so `search.py` reconstructs one from character offsets, with `300 - 60` hardcoded. Changing the `chunk_fixed` defaults without updating it silently corrupts the scores.
- The E5 model expects the `passage: ` and `query: ` prefixes added in `dense`.
- A single-question `search.py` run uses the `phrases` strategy, while `rag.py` uses `sections`, so their retrieved passages can differ.
- `finetune.py --rapide` also saves to `adaptateur-lora/`, overwriting a full training run. No script reloads the adapter.
- With only 8 evaluation questions, one result moves hit@k by 12.5 points; do not read small differences as significant.
