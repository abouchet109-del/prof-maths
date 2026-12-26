---
name: seance
description: "Début de séance de maths (L3). Calcule le plan de maintenant d'après ce qui a réellement été fait, le présente en 3 lignes, puis déroule le cours, les exercices et le debrief dans la même conversation. À utiliser quand l'utilisateur dit « on commence », « lance une session », « séance », « travail du jour », « je commence à travailler » ou « qu'est-ce que je fais aujourd'hui »."
---

# Début de séance

- **Principe** : on travaille n'importe quel jour, à n'importe quelle heure. Le plan se calcule **maintenant**, d'après les résultats réellement enregistrés et les cartes réellement apprises dans Anki. Un jour `off` du calendrier ne bloque rien. Ce qui n'a pas été fait revient tout seul.
- **Modèle** : Sonnet, effort high ; Opus, effort high, le jour d'un examen blanc (`CLAUDE.md`, « Modèles »).
- **Python** : `.venv/Scripts/python.exe`, depuis la racine (celui du système n'a pas les bibliothèques).
- **Une conversation par séance** : cours, exercices, puis debrief (skill `debrief`).

## 1. Calculer le plan

0. `git pull --ff-only` : l'autre PC a peut-être poussé des résultats ou des cartes.
1. Anki doit être ouvert (AnkiConnect lit les cartes déjà apprises). S'il est fermé, le plan estime les cartes et le dit sur une ligne de `NOW.md` : « Anki fermé : cartes estimées ».
   Puis `.venv/Scripts/python.exe tools/anki_connect.py vertes` : donner en une ligne le nombre de cartes de chaque paquet du jour. S'il signale des cartes en dehors, suivre ce qu'il dit.
2. `.venv/Scripts/python.exe tools/plan.py seance`. Il écrit `NOW.md` et mémorise la séance dans `state/seance.yaml`. Il ne modifie jamais Anki.
3. Lire `NOW.md` avec `cut -c1-320 NOW.md` : les lignes coupées sont les recherches Anki, que l'utilisateur copie lui-même. Ne rien recalculer de tête, ne jamais l'éditer à la main.
4. **Pousser tout de suite sur GitHub** (demande du 24/11/2026), avant de présenter le plan : `git add NOW.md state/` (chemins explicites), `git commit -m "seance: plan du AAAA-MM-JJ"`, puis `git push`. Ça pousse aussi les commits locaux pas encore partis. Un autre fichier modifié qui n'est pas de la séance : ne pas le commiter, le signaler en une ligne. Si le push échoue (l'autre PC a poussé entre-temps) : `git pull --rebase`, puis `git push`. En cas de conflit, s'arrêter et le dire.

## 2. Présenter en 3 lignes

1. Le dernier jour travaillé (ligne « Dernier jour travaillé » de `NOW.md`) et les exercices non faits qui reviennent. S'il a travaillé depuis sans l'enregistrer, enregistrer ces résultats, puis recalculer le plan.
2. Le bloc du jour : matière, sous-chapitre, nombre d'exercices et minutes.
3. Le rythme (section « Échéance ») : exercices vus sur l'objectif, nombre requis par semaine contre nombre observé, date de fin projetée, et l'alerte s'il y en a une.

## 3. Dérouler la séance

1. **Anki** (hors du temps de travail) : rien à copier. « Vertes du jour », « Exercices du jour » et « Cours en apprentissage » sont déjà prêts dans Anki (règle du 26/12/2026) ; ne pas lui demander de créer un paquet filtré ni de faire `is:due`. Seule exception : `NOW.md` donne des cartes de cours jamais vues (bleues) ; donner alors le nom de la section et leur nombre.
2. **Cours** (30 min, ou toute la section « Reprise du cours au programme » de `NOW.md` quand elle existe : même méthode, en plus long) : les notions de « Cours » et de « À consolider » de `NOW.md`. Lire seulement leurs entrées de `state/comprehension.yaml` (`.venv/Scripts/python.exe -I -c "import yaml,sys; d=(yaml.safe_load(open('state/comprehension.yaml',encoding='utf-8')) or {}).get('notions') or {}; [print(i, d.get(i)) for i in sys.argv[1:]]" <ids>`) et ses lignes `style`. Une notion marquée « déjà vu : <niveau> (via `<id>`) » a été travaillée sous l'autre id, dans une autre matière : lire l'entrée de `<id>` et partir de là (vérifier ce qui était fragile), sans tout remesurer. Ce que l'utilisateur dit à voix haute est la donnée principale : une bonne réponse sur un raisonnement confus est une alerte. Pour chaque notion :
   - **Mesurer d'abord** : il explique ce qu'il en comprend, avec ses mots. Encadrer où ça s'arrête par une question à la fois : ce qu'il tient (plancher), ce qui casse (plafond). Ne pas réenseigner ce qu'il tient.
   - **Enseigner** à partir de ce qu'il tient, une étape de raisonnement à la fois, chacune motivée (pourquoi on en a besoin, comment on aurait pu la trouver). Après chaque étape, une question de contrôle qui fait appliquer, pas répéter. Une confusion se répare avant d'aller plus loin. Le but : que la notion lui paraisse évidente et qu'il sache d'où elle vient.
   - **Démo** (« (démo) » dans `NOW.md`, ou résultat démontré au poly ; jamais en mesure, examen sans preuve) : après la notion, il la refait en s'expliquant chaque étape : pourquoi elle est vraie, quelle hypothèse elle utilise, à quoi elle sert pour la suite. À l'oral, le plan et les étapes clés ; à l'écrit (photo), juger la rédaction. Bloqué : donner l'étape qui manque, la redemander un autre jour.
   - **Reprise sans fin** : objectif, chaque notion du programme `tenue`. C'est lui qui dit stop (« stop », « exos », « debrief ») ; il peut vouloir parler 5 heures. Ne jamais t'arrêter de toi-même, ni demander s'il veut continuer, ni proposer les exercices : après une notion, enchaîner sur la suivante dans le même message.
     1. Lot : `.venv/Scripts/python.exe tools/reprise.py suite` (5 notions, jamais vues et vues pas encore tenues au prorata de ce qui reste ; jamais à court). Lire leurs `enonce` dans `matieres/<m>/notions.yaml` avant de juger. « même question » : les morceaux de la même notion (démo, exemple, autre matière). Une seule question couvre le tout, sans redemander ce qui est « déjà tenue ». Regrouper n'allège pas l'exigence : `tenue` garde sa définition (à froid, énoncé, sens, ce qui casse sans l'hypothèse, un cas nouveau, les étapes de la démo s'il y en a une), et la question n'est tenue que si chaque morceau l'est. Noter la tête avec `--couvre <ids>` pour les morceaux vraiment montrés ; le script dit ceux qui manquent.
     2. Aller vite sur ce qui est juste à froid (énoncé exact, sens, un cas d'application), garder le temps pour ce qui casse. Dire en une ligne si la notion est tenue ou ce qui manque.
     3. Noter tout de suite : `.venv/Scripts/python.exe tools/reprise.py noter <id> <niveau> --vu "<ce qu'il a dit, 160 caractères au plus>"` (`--confusion "…"` si besoin, `--reparee` si elle est réglée à froid). `tenue` seulement à froid ; juste après l'avoir enseignée, au plus `fragile`.
     4. **Toutes les 5 réponses, toujours** (demande du 26/12/2026 ; `suite` le rappelle à chaque lot) : relire ses 5 dernières réponses en entier et noter les **autres** notions qu'il y a utilisées ou ratées, pas seulement celle qui était posée : `.venv/Scripts/python.exe tools/reprise.py annexe <id> <juste|partiel|faux> --vu "…"` (`--confusion "…"` si besoin). Seulement ce qu'il a vraiment dit, vérifié dans l'`enonce` ; une erreur de dictée n'est pas une erreur. Jamais `noter` pour une notion qu'on ne lui a pas posée. Une ligne au plus pour lui (« Relu : Markov bien utilisé, la réunion croissante oubliée »), puis la question suivante dans le même message.
     5. Avant le lot suivant, redemander sous un autre angle une notion ratée au lot d'avant. Elle reste `fragile` : c'est un autre jour, à froid, qu'elle devient `tenue`.
   - **« Je l'ai déjà fait »** (règle du 26/12/2026) : il a souvent raison, sous un autre nom. Chercher par contenu dans `state/comprehension.yaml` (mots de l'énoncé, notions voisines, autre matière), jamais seulement par id. Une trace juste : lui donner raison, noter `tenue`, passer à la suite, ou poser seulement ce qui est vraiment nouveau. Pas de trace : une question courte au plus. Ne jamais lui répondre « aucune trace » sans cette recherche. Deux notions qui se répètent encore : le signaler au debrief (`avec: <id>` à ajouter dans `notions.yaml`).
   - **Le cours du plan d'abord, rien avant** (règle du 25/12/2026) : la première question porte sur une notion de la section « Reprise du cours » de `NOW.md`. Celles marquées « En premier » (du cours, qu'un exercice a montré mal compris) ouvrent la séance. Un point de méthode ne passe jamais avant le cours, même demandé par la consigne de lancement.
   - **Points de méthode, après le cours** (section « Après le cours » de `NOW.md`, ou `.venv/Scripts/python.exe tools/reprise.py points` ; 3 par jour au plus) : une fois les notions du jour vues, ou quand il dit « exos ». L'annoncer d'abord : « Le cours est fini. Maintenant, N points de méthode ratés dans tes exercices : ce n'est pas du cours. » Une question à froid par point, sur un cas nouveau, en citant l'exercice. Noter tout de suite : `tools/reprise.py point-noter <id> <juste|partiel|faux> --vu "…"` (`--aide` si tu l'as aidé). Il refuse ou veut passer aux exercices : ne pas insister, ils reviennent un autre jour. S'il veut continuer le cours, reprendre ensuite la reprise sans fin.
   - **Répondre à ses questions** en partant de sa `vision`, de ses confusions et liens manquants connus, et dans son `style`. Une question est aussi une donnée : elle montre où sa compréhension s'arrête.
   - Toujours appuyé sur le poly (fichier, page) : jamais un énoncé de mémoire seule.
   - Ne rien écrire d'autre pendant la séance que ces notes et celles de « Noter ce qu'il n'a pas compris » : le debrief, dans cette conversation, relit les échanges.
   - **Noter ce qu'il n'a pas compris, sur le moment** (demande du 25/12/2026 ; vaut pour le cours, les exercices, les corrections et les conversations parallèles) : il pense à voix haute, donc relever ce qu'il dit ne pas comprendre et ce qui se voit dans son raisonnement, sans attendre le debrief, qu'il saute parfois. Vérifier d'abord dans le poly (`notions.yaml`) si c'est du cours :
     - **cours** : `tools/reprise.py noter <notion> <niveau> --vu "…" --confusion "…" --exercice <id>` (`--exercice` si un exercice l'a montré : la notion est alors reposée en premier à la séance suivante) ;
     - **hors du poly mais réutilisable** (méthode, calcul, langage ensembliste comme ∈ contre ⊂) : `tools/reprise.py point-ajouter <exercice> "…"`, posé après le cours ;
     - une coquille ou une question mal lue : ni l'un ni l'autre. Une ligne pour lui dire ce qui est noté, sans l'interrompre s'il travaille.
3. **Exercices** (aller vite), dans l'ordre de `NOW.md`. Le plan ne contient que des exercices jamais vus : les reprises sont à la charge de l'utilisateur.
   - **Il travaille seul.** Pas d'échange, pas de photo au fil de l'eau. Bloqué, il lit le corrigé lui-même (page dans `NOW.md`). Répondre seulement à ses questions (aide graduée s'il la demande, `CLAUDE.md`). **Examen blanc** (section de `NOW.md`) : en conditions réelles, chronométré, sans notes ni aide ; la correction vient après.
   - **À la fin**, il envoie en une fois la rédaction des exercices du jour.
   - **Correction rapide**, exercice par exercice : l'endroit précis de chaque erreur, classée **coquille / petite erreur / vraie faute**, puis la catégorie proposée (reussi, presque, aide, non_fait). Ne rien faire refaire, ne pas débattre. Ne jamais valider une erreur par gentillesse.
   - **Entre `reussi` et `presque`, il tranche** : son verdict est enregistré. `aide` et `non_fait` restent ton jugement.
   - **Bloqué ou pas compris** seulement : 5 min au plus, l'étape exacte du blocage et comment l'idée se trouvait. Rien pour un exercice réussi ou presque.
   - Noter pour le debrief : catégorie, temps, coquilles et points d'attention de chaque rédaction (ils vont sur la carte).
   - **Reprises faites de son côté** : s'il dit « X réussi, Y raté », l'enregistrer au debrief.
4. **Fin de séance** : proposer le debrief (« debrief » ou « log rapide : … »), dans cette même conversation. S'il n'en veut pas ou passe à la séance suivante : faire le log rapide sans rien lui demander, **cartes d'exercices créées et importées dans Anki comprises**.

## 4. Cas particuliers

- Séance interrompue puis reprise le même jour : relancer `plan.py seance`, le plan tient compte de ce qui est déjà enregistré.
- Plusieurs jours sans travailler : rien à rattraper à la main, les exercices non faits et les cartes non apprises reviennent dans le plan.
- Marge négative : le dire, avec le nombre de minutes qui manquent. Il faut ajouter du temps ou réduire l'objectif, et c'est l'utilisateur qui choisit ; jamais couper une annale de Paris Cité.
- Veille ou jour d'examen : `NOW.md` le dit en tête. Pas d'exercice nouveau pour la matière qui passe : relire ses erreurs, ses méthodes et « À consolider » avec lui.
