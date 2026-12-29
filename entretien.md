# Préparation d'entretien : questions et réponses

Les réponses s'appuient sur les résultats du projet (voir `test-rag.md`). Ne pas les apprendre par cœur : retenir les idées et un exemple chiffré pour chacune.

## 1. Quand un tuning est-il justifié, et quand le RAG suffit-il ?

**Ma première réponse**
Un tuning modifie une partie du modèle pour l'adapter à notre cas d'usage. Le RAG seul suffit si on fait de la recherche dans les documents.

**Ce qu'il faut corriger**
- Le LoRA n'écrase rien : les poids du modèle de base sont gelés, on entraîne à côté de petites matrices (460 800 paramètres, soit 0,34 % de SmolLM2-135M). On peut retirer l'adaptateur et retrouver le modèle d'origine. Un tuning complet, lui, modifie tous les poids.
- La vraie différence est ce qu'on apprend : le tuning apprend un comportement ou un format, le RAG apporte une connaissance qu'on peut changer.

**Réponse pour l'entretien**
> Le RAG suffit quand le besoin est de répondre à partir de documents qui changent : on modifie la doc, pas le modèle, et on peut citer la source. Sur mon projet, quand une question échouait, ajouter une phrase à la doc l'a corrigée tout de suite.
> Un tuning se justifie quand on veut changer le comportement du modèle : un format de sortie, un ton, une classification. J'ai entraîné un LoRA pour transformer un message client en JSON avec une catégorie et une priorité : il est passé de 11 à 17 réponses exactes sur 36.
> On ne fait pas de tuning pour apprendre des faits : le modèle les retient mal, ne cite pas sa source, et il faut réentraîner à chaque changement de procédure.

**À retenir** : connaissance → RAG, comportement → tuning.

## 2. Peut-on combiner RAG et tuning ? Un exemple dans le support télécom ?

**Ma première réponse**
Le tuning pour adapter le modèle aux questions métier orientées service client. Le RAG pour stocker nos procédures et répondre avec elles, pas avec des généralités.

**Ce qu'il faut préciser**
« Questions métier » est flou : on peut comprendre « apprendre les procédures au modèle », ce qui est le rôle du RAG. Le tuning apprend la façon de répondre :
- le ton du service client (vouvoiement, phrases courtes) ;
- un format fixe, comme le JSON `{categorie, priorite}` ;
- refuser proprement quand la doc ne contient pas la réponse. Sur mon test de 30 questions, le modèle Qwen3-4B a raté 2 refus sur 9 (voyant vert, client à l'étranger) : des exemples de « je ne sais pas » en tuning pourraient corriger ce comportement, ce qu'aucune doc ne ferait.

**Réponse pour l'entretien**
> Un message client arrive. Un petit modèle tuné en LoRA le classe : catégorie « box », priorité haute. Le RAG cherche ensuite dans les procédures de la catégorie « box » et passe les bons passages au modèle, qui rédige la réponse dans le ton maison et cite sa source. Le tuning gère le comportement, le RAG gère la connaissance.

## 3. Pourquoi ne peut-on pas dire qu'un RAG est fiable avec 12 questions ?

> C'est trop peu : une seule réponse change le score de plusieurs points, et 12 questions ne couvrent pas les cas difficiles. J'ai élargi le test à 30 questions avec des types différents : questions de la doc, questions à refuser, pièges et questions qui touchent deux sections. Le RAG a correctement refusé 7 des 9 questions à refuser, et les 2 échecs n'apparaissaient pas avec 12 questions.

## 4. Peut-on filtrer les mauvaises réponses avec un seuil de score ?

> Non, je l'ai testé. Le 1er passage score de 0,85 à 0,93 pour les questions de la doc, et de 0,79 à 0,88 pour celles à refuser : les deux plages se recouvrent. Le score mesure la ressemblance avec la question, pas la présence de la réponse. C'est le modèle qui juge s'il peut répondre.

## 5. La recherche mixte (mots + embeddings) est-elle meilleure ?

> Pas sur mon corpus. Sur 8 questions, elle fait 88 % de hit@1, comme les embeddings seuls. Elle ne corrige pas une question où le mot manque dans la doc (« sans fil » alors que la doc dit « Wi-Fi ») : le TF-IDF ne peut rien trouver si le mot n'existe pas. Elle devient utile sur une grosse doc avec des codes ou des noms exacts que les embeddings brouillent.

## 6. Si plusieurs sections ont presque le même score, laquelle choisir ?

> Une égalité exacte est presque impossible, mais les scores proches sont fréquents. Dans ce cas, je donne plusieurs passages au modèle (les deux meilleurs dans mon projet) et il choisit dans le contexte. D'autres indices existent : l'écart entre le 1er et le 2e score, l'accord entre plusieurs méthodes de recherche, un modèle de reclassement (reranker), ou les métadonnées des passages. Si tout est proche, la question est souvent vague : le mieux est de demander une précision au client plutôt que de deviner.

## 7. L'écart entre le 1er et le 2e score peut-il signaler une question à refuser ?

**Ma réponse**
L'écart aide à repérer les refus mais ne remplace pas le modèle. Un petit écart donne plus de travail au modèle, d'où l'importance d'un bon modèle pour garantir une bonne réponse.

**Réponse pour l'entretien**
> Je l'ai mesuré sur 30 questions. Les 3 plus petits écarts, sous 0,015, sont tous des questions à refuser, et aucune question à refuser ne dépasse 0,046. Mais entre les deux, tout se mélange : une question à deux sections a aussi un petit écart, puisque deux passages sont vraiment utiles. L'écart est donc un signal d'alerte, pas une règle. Quand il est petit, c'est au modèle de juger, et c'est là qu'il se trompe le plus : un modèle faible refuse à tort, un modèle plus fort peut inventer. J'ai eu un cas d'invention avec un écart de 0,011.
