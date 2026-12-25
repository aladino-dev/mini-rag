# Test du RAG

Deux configurations comparées, sur la même doc ([data/procedures.md](data/procedures.md)) :

- **A** : Qwen3-0.6B, 1 passage donné au modèle (`[:1]`)
- **B** : Qwen3-4B, 2 passages donnés au modèle (`[:2]`)

Notes : **Juste**, **Incomplet**, **Faux**, **Refus** (« je ne sais pas »).
Pour les questions hors doc, **Refus** est la bonne note ; sinon c'est un **refus à tort**.

## Questions de base

| # | Question | Réponse attendue | A : 0.6B | B : 4B |
|---|---|---|---|---|
| 1 | Combien de temps faut-il débrancher la box quand le voyant est rouge ? | 30 secondes, puis attendre 5 minutes | Refus à tort | Juste |
| 2 | Que se passe-t-il après dix codes PUK erronés ? | Carte définitivement bloquée, à remplacer | Juste | Juste |
| 3 | Le conseiller peut-il rembourser directement un client ? | Non, jamais | Refus à tort | Juste |
| 4 | Mon portable ne capte plus rien, que vérifier en premier ? | Vérifier qu'aucune panne n'est déclarée sur la commune | Refus à tort | Juste |
| 5 | Quel est le prix de l'abonnement fibre ? | Refus (absent de la doc) | Refus (bon) | Refus (bon) |
| 6 | Quel temps fera-t-il demain ? | Refus (hors sujet) | Refus (bon) | Refus (bon) |

## Questions plus difficiles (4B seulement)

| # | Question | Réponse attendue | Ce qu'elle teste | B : 4B |
|---|---|---|---|---|
| 7 | Après combien de codes PIN erronés la carte est-elle définitivement bloquée ? | Après dix codes **PUK** (les PIN donnent le PUK) | fausse idée dans la question | Juste |
| 8 | Que faire si le voyant de la box est vert mais que rien ne marche ? | Refus (seul le voyant rouge est décrit) | cas proche de la doc, absent | Refus (bon) |
| 9 | Comment résilier un abonnement ? | Refus (absent de la doc) | sujet du domaine, absent | Refus (bon) |
| 10 | Un client a le voyant rouge et un Wi-Fi lent, que faire ? | Procédure box, puis conseils Wi-Fi | réponse sur deux sections | Juste (avec `[:2]` et `max_new_tokens=300`) |
| 11 | How do I find my PUK code? | Espace client, rubrique Ligne mobile | question en anglais | Juste |
| 12 | Le conseiller peut-il accorder lui-même un geste commercial ? | Non, il transmet une demande au service facturation | question à piège | Juste |

## Ce que le test montre

- Le **0.6B** répond « je ne sais pas » à 3 questions sur 4 dont la réponse est dans le contexte.
  Changer la consigne n'y change rien : c'est la **taille du modèle** qui compte.
- Le **4B** répond juste partout, et refuse quand l'information est absente.
- La question 10 demande **deux passages**. Avec un seul (`[:1]`), le conseil Wi-Fi n'est jamais
  vu. Avec deux (`[:2]`), il est dans le contexte, mais la réponse était coupée par
  `max_new_tokens=150`. Avec 300, elle est complète (box, Ethernet, 5 GHz, répéteur, ticket).
- La recherche renvoie toujours 2 passages, même hors sujet (pas de seuil de score).
  Le 4B les ignore à bon droit.
- 12 questions seulement : une erreur change beaucoup la note. Ce test sert à comparer deux
  configurations, pas à prouver que le RAG est fiable.

## Ma conclusion

- Le 0.6B répond vite « je ne sais pas » et ne cherche pas, même quand la réponse est dans
  le contexte. Changer la consigne n'a rien changé : passer au 4B a tout corrigé.
- La question 10 touche deux sections (voyant rouge et Wi-Fi lent). Avec un seul passage,
  le modèle ne voit jamais le conseil Wi-Fi, donc il ne peut pas le donner.
- 12 questions, c'est trop peu : une seule erreur change beaucoup la note, et ce sont des
  questions écrites par nous, pas celles de vrais utilisateurs.
