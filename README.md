# Mini-projet : chunking, embeddings, RAG, LoRA

    python -m venv .venv
    source .venv/bin/activate        # Windows : .venv\Scripts\activate
    pip install -r requirements.txt

    python chunking.py                   # 1. découpage
    python search.py --sans-modele       # 2a. recherche par mots (TF-IDF)
    python search.py                     # 2b. avec embeddings
    python rag.py "Où trouver le code PUK ?"   # 3. RAG
    python finetune.py --rapide          # 4a. vérification
    python finetune.py                   # 4b. entraînement LoRA

Les modèles se téléchargent depuis Hugging Face au premier lancement.
Toutes les données sont inventées. N'y mettez pas de données client.
# mini-rag
