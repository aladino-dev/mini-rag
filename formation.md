# Formation IA : lancer le mini-projet dans VS Code

Objectif : à la fin, savoir construire un petit RAG, mesurer sa qualité,
expliquer pourquoi il se trompe, et dire quand un fine-tuning serait justifié.

## Règles du jeu

- Aucune donnée de l'entreprise, ni ici ni sur un compte d'essai. Les données du projet sont inventées.
- Un commit par étape, avec un message clair (voir la fin du fichier).
- Environ 6 heures par semaine : 3 h Azure, 2 h projet, 1 h entretien. Peu et régulier.
- Pour chaque étape, noter dans la feuille « Objectifs du mini-projet » : statut, semaine, commit.

## 0. Installation (une seule fois)

Ouvrir le dossier `mini-rag` dans VS Code (Fichier > Ouvrir un dossier), puis le terminal (Ctrl+ù).

    python -m venv .venv
    source .venv/bin/activate        # Windows : .venv\Scripts\activate
    pip install -r requirements.txt

Dans VS Code : Ctrl+Maj+P, « Python: Select Interpreter », choisir celui de `.venv`.
Sous Windows, si `python` n'est pas reconnu, essayer `py`.

Le premier `pip install` est long (PyTorch). Les étapes 1 et 2a n'ont pas besoin des modèles.

## Semaine 1 : chunking et recherche par mots

- [ ] Lancer `python chunking.py` et noter le nombre de chunks par stratégie.
- [ ] Lancer `python search.py --sans-modele` et noter hit@1 et hit@3 de chaque stratégie.
- [ ] Ouvrir `data/procedures.md` et `data/questions.json` pour comprendre ce qu'on cherche.
- [ ] Répondre par écrit : pourquoi une stratégie gagne-t-elle ? Quelle question échoue, et pourquoi ?
- [ ] Commit : « Chunking et recherche par mots : résultats ».
- [ ] Entretien (1 h) : répondre à voix haute à « Comment savez-vous que votre agent répond correctement ? ».

## Semaine 2 : embeddings et mesure

- [ ] Lancer `python search.py` (avec embeddings). Le modèle se télécharge au premier lancement.
- [ ] Comparer avec la recherche par mots : quelles questions changent de résultat ?
- [ ] Rappel : un seul résultat change le score de 12,5 points (8 questions). C'est un outil pour comprendre, pas une preuve.
- [ ] Commit : « Embeddings et mesure hit@k ».
- [ ] Entretien : reprendre la même question, sans notes.

## Semaine 3 : RAG complet et LoRA

- [ ] `python rag.py "Où trouver le code PUK ?"` puis une question hors sujet : que répond le modèle ?
- [ ] `python finetune.py --rapide` (vérification), puis `python finetune.py` (entraînement).
- [ ] Comparer avant et après : JSON valides, correspondances exactes.
- [ ] Commit : « RAG complet et LoRA ».
- [ ] Azure : créer le compte d'essai (adresse personnelle), régler l'alerte de budget, déployer un premier modèle dans Foundry.
- [ ] Entretien : question sur la sécurité.

## Semaine 4 : évaluation

- [ ] Remplir la feuille « Test RAG : avant et après » avec des questions inventées (Juste, Incomplet, Faux, Refus).
- [ ] Azure : brancher une recherche sur les documents inventés du projet.
- [ ] Commit : « Jeu de test et évaluation ».

## Semaine 4 bis : renforcer le RAG

Chaque étape part d'une faiblesse constatée dans `test-rag.md`. Les tâches de fond (écrire, lancer, noter) sont à faire soi-même.

- [x] Écrire la conclusion de `test-rag.md` avec ses mots (le 0.6B refuse, le 4B répond).
- [x] Passer `max_new_tokens` à 300 dans `rag.py`, relancer la question 10 et corriger sa note.
- [x] Script d'évaluation : poser les 12 questions en un lancement, avec un tableau contexte et réponse. Les notes restent à faire à la main. Commit : « Script d'évaluation du RAG ».
- [x] Citer la source : afficher la section d'où vient la réponse. Commit : « RAG : citation de la source ».
- [x] Seuil de score : ne garder un passage que s'il est assez proche. Le choisir en regardant les scores des 12 questions, puis refaire le test pour vérifier qu'aucune réponse juste ne disparaît.
  Résultat de l'expérience : aucun seuil ne sépare les cas. Le 1er passage score de 0.85 à 0.91 pour les questions de la doc et de 0.79 à 0.88 pour celles à refuser (voyant vert 0.88, résilier 0.86). Le score mesure la ressemblance avec la question, pas la présence de la réponse. Seuil non retenu : c'est le modèle qui juge s'il peut répondre.
- [x] Écart entre le 1er et le 2e score (`ecart_scores.py`) : il aide à repérer les refus, sans remplacer le modèle.
  Résultat : les 3 plus petits écarts (moins de 0.015) sont des refus, et aucun refus n'a un écart au-dessus de 0.046. Entre les deux, refus, questions de la doc et questions à deux sections se mélangent. Un petit écart donne plus de travail au modèle : un modèle faible y refuse à tort (0.6B) ou y invente (4B, client à l'étranger, écart 0.011).
- [x] Élargir le test à 30 questions, dont des questions hors doc et des questions à deux sections.
  Résultat avec la consigne « 3 phrases maximum » : la question 30 n'est plus coupée, mais 2 refus sur 9 sont ratés (voyant vert, client à l'étranger). Consigne gardée telle quelle, les refus sont à surveiller.
- [ ] Recherche mixte (mots + embeddings) : corrige-t-elle l'échec « sans fil » sans modifier la doc ?
- [x] Entretien : « Quand un tuning est-il justifié, et quand le RAG suffit-il ? » Réponses dans `entretien.md`.

### Prolongements du LoRA

- [ ] Ajouter 10 à 15 phrases variées à `data/train.jsonl` (jamais celles du test), relancer et suivre la note (17/36 au départ).
- [ ] Noter la catégorie et la priorité séparément, pas seulement la réponse exacte.
- [ ] Comparer avec un modèle plus gros sans tuning, simplement guidé par la consigne.

## Semaines 5 et 6 : MCP

- [ ] Suivre le cours Anthropic Academy « Introduction to MCP ».
- [ ] Exposer la recherche comme un outil `chercher_procedure`, en lecture seule (Claude prépare l'extension sur demande).

## Quand une commande échoue

Copier le message d'erreur complet dans la conversation avec Claude, avec la commande lancée.
Ne jamais y coller de données de l'entreprise.

## Commits

    git status
    git add -A
    git commit -m "Chunking et recherche par mots : résultats"
    git log --oneline

Ne pas pousser sur GitHub avant d'avoir relu le contenu. Dépôt privé au début.