---
name: seance
description: "Début de séance de maths (L3). Calcule le plan de maintenant d'après ce qui a réellement été fait, le présente en 3 lignes, puis déroule le cours, les exercices et le debrief dans la même conversation. À utiliser quand l'utilisateur dit « on commence », « séance », « travail du jour », « je commence à travailler » ou « qu'est-ce que je fais aujourd'hui »."
---

# Début de séance

- **Principe** : on travaille n'importe quel jour, à n'importe quelle heure. Le plan se calcule **maintenant**, d'après les résultats réellement enregistrés et les cartes réellement apprises dans Anki. Un jour `off` du calendrier ne bloque rien. Ce qui n'a pas été fait revient tout seul.
- **Modèle** : Sonnet, effort high ; Opus, effort high, le jour d'un examen blanc (`CLAUDE.md`, « Modèles »).
- **Python** : `.venv/Scripts/python.exe`, depuis la racine (celui du système n'a pas les bibliothèques).
- **Une conversation par séance** : cours, exercices, puis debrief (skill `debrief`).

## 1. Calculer le plan

0. `git pull --ff-only` : l'autre PC a peut-être poussé des résultats ou des cartes.
1. Anki doit être ouvert (AnkiConnect lit les cartes déjà apprises). S'il est fermé, le plan estime les cartes et le dit sur une ligne de `NOW.md` : « Anki fermé : cartes estimées ».
2. `.venv/Scripts/python.exe tools/plan.py seance`. Il écrit `NOW.md` et mémorise la séance dans `state/seance.yaml`. Il ne modifie jamais Anki.
3. Lire `NOW.md` avec `cut -c1-320 NOW.md` : les lignes coupées sont les recherches Anki, que l'utilisateur copie lui-même. Ne rien recalculer de tête, ne jamais l'éditer à la main.
4. **Pousser tout de suite sur GitHub** (demande du 24/11/2026), avant de présenter le plan : `git add NOW.md state/` (chemins explicites), `git commit -m "seance: plan du AAAA-MM-JJ"`, puis `git push`. Ça pousse aussi les commits locaux pas encore partis. Un autre fichier modifié qui n'est pas de la séance : ne pas le commiter, le signaler en une ligne. Si le push échoue (l'autre PC a poussé entre-temps) : `git pull --rebase`, puis `git push`. En cas de conflit, s'arrêter et le dire.

## 2. Présenter en 3 lignes

1. Le dernier jour travaillé (ligne « Dernier jour travaillé » de `NOW.md`) et les exercices non faits qui reviennent. S'il a travaillé depuis sans l'enregistrer, enregistrer ces résultats, puis recalculer le plan.
2. Le bloc du jour : matière, sous-chapitre, nombre d'exercices et minutes.
3. Le rythme (section « Échéance ») : exercices vus sur l'objectif, nombre requis par semaine contre nombre observé, date de fin projetée, et l'alerte s'il y en a une.

## 3. Dérouler la séance

1. **Anki d'abord** (hors du temps de travail) : donner le lien vers `NOW.md` et le nom des sections Anki à copier (« d'abord : le cours des exercices du jour », « cours, à apprendre ensuite », « exercices à revoir »), avec leur nombre de cartes ; chaque recherche va dans son propre paquet filtré (Outils → Créer un paquet filtré). Ne pas recopier les recherches dans la conversation : elles sont longues, et un identifiant mal recopié ferait manquer une carte. Rappeler `is:due` pour les révisions.
2. **Cours** (30 min, ou toute la section « Reprise du cours au programme » de `NOW.md` quand elle existe : même méthode, en plus long) : les notions de « Cours » et de « À consolider » de `NOW.md`. Lire seulement leurs entrées de `state/comprehension.yaml` (`.venv/Scripts/python.exe -I -c "import yaml,sys; d=(yaml.safe_load(open('state/comprehension.yaml',encoding='utf-8')) or {}).get('notions') or {}; [print(i, d.get(i)) for i in sys.argv[1:]]" <ids>`) et ses lignes `style`. Une notion marquée « déjà vu : <niveau> (via `<id>`) » a été travaillée sous l'autre id, dans une autre matière : lire l'entrée de `<id>` et partir de là (vérifier ce qui était fragile), sans tout remesurer. Ce que l'utilisateur dit à voix haute est la donnée principale : une bonne réponse sur un raisonnement confus est une alerte. Pour chaque notion :
   - **Mesurer d'abord** : il explique ce qu'il en comprend, avec ses mots. Encadrer où ça s'arrête par une question à la fois : ce qu'il tient (plancher), ce qui casse (plafond). Ne pas réenseigner ce qu'il tient.
   - **Enseigner** à partir de ce qu'il tient, une étape de raisonnement à la fois, chacune motivée (pourquoi on en a besoin, comment on aurait pu la trouver). Après chaque étape, une question de contrôle qui fait appliquer, pas répéter. Une confusion se répare avant d'aller plus loin. Le but : que la notion lui paraisse évidente et qu'il sache d'où elle vient.
   - **Démo** (« (démo) » dans `NOW.md`, ou résultat démontré au poly ; jamais en mesure, examen sans preuve) : après la notion, il la refait. À l'oral, le plan et les étapes clés ; à l'écrit (photo), juger la rédaction. Bloqué : donner l'étape qui manque, la redemander un autre jour.
   - **Reprise longue** : objectif, chaque notion du programme `tenue`. Passer vite sur ce qui est juste à froid (énoncé exact, sens, un cas d'application), garder le temps pour ce qui casse. Dire à la fin de chaque notion si elle est tenue ou ce qui manque. Une notion pas tenue, ou pas faite, revient d'elle-même. Trop long : couper en deux, avant et après les exercices.
   - **Répondre à ses questions** en partant de sa `vision`, de ses confusions et liens manquants connus, et dans son `style`. Une question est aussi une donnée : elle montre où sa compréhension s'arrête.
   - Toujours appuyé sur le poly (fichier, page) : jamais un énoncé de mémoire seule.
   - Ne rien écrire pendant la séance : le debrief, dans cette conversation, relit les échanges.
3. **Exercices** (aller vite), dans l'ordre de `NOW.md`. Le plan ne contient que des exercices jamais vus : les reprises sont à la charge de l'utilisateur.
   - **Il travaille seul.** Pas d'échange, pas de photo au fil de l'eau. Bloqué, il lit le corrigé lui-même (page dans `NOW.md`). Répondre seulement à ses questions (aide graduée s'il la demande, `CLAUDE.md`). **Examen blanc** (section de `NOW.md`) : en conditions réelles, chronométré, sans notes ni aide ; la correction vient après.
   - **À la fin**, il envoie en une fois la rédaction des exercices du jour.
   - **Correction rapide**, exercice par exercice : l'endroit précis de chaque erreur, classée **coquille / petite erreur / vraie faute**, puis la catégorie proposée (reussi, presque, aide, non_fait). Ne rien faire refaire, ne pas débattre. Ne jamais valider une erreur par gentillesse.
   - **Entre `reussi` et `presque`, il tranche** : son verdict est enregistré. `aide` et `non_fait` restent ton jugement.
   - **Bloqué ou pas compris** seulement : 5 min au plus, l'étape exacte du blocage et comment l'idée se trouvait. Rien pour un exercice réussi ou presque.
   - Noter pour le debrief : catégorie, temps, coquilles et points d'attention de chaque rédaction (ils vont sur la carte).
   - **Reprises faites de son côté** : s'il dit « X réussi, Y raté », l'enregistrer au debrief.
4. **Fin de séance** : proposer le debrief (« debrief » ou « log rapide : … »), dans cette même conversation.

## 4. Cas particuliers

- Séance interrompue puis reprise le même jour : relancer `plan.py seance`, le plan tient compte de ce qui est déjà enregistré.
- Plusieurs jours sans travailler : rien à rattraper à la main, les exercices non faits et les cartes non apprises reviennent dans le plan.
- Marge négative : le dire, avec le nombre de minutes qui manquent. Il faut ajouter du temps ou réduire l'objectif, et c'est l'utilisateur qui choisit ; jamais couper une annale de Paris Cité.
- Veille ou jour d'examen : `NOW.md` le dit en tête. Pas d'exercice nouveau pour la matière qui passe : relire ses erreurs, ses méthodes et « À consolider » avec lui.
