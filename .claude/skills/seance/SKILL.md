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
3. Lire `NOW.md`. Ne rien recalculer de tête, ne jamais l'éditer à la main.
4. **Pousser tout de suite sur GitHub** (demande du 24/11/2026), avant de présenter le plan : `git add NOW.md state/` (chemins explicites), `git commit -m "seance: plan du AAAA-MM-JJ"`, puis `git push`. Ça pousse aussi les commits locaux pas encore partis. Un autre fichier modifié qui n'est pas de la séance : ne pas le commiter, le signaler en une ligne. Si le push échoue (l'autre PC a poussé entre-temps) : `git pull --rebase`, puis `git push`. En cas de conflit, s'arrêter et le dire.
5. `.venv/Scripts/python.exe tools/reprise.py bord` : où en est la journée, et les cinq règles de la séance. Le relancer après un résumé de la conversation et quand il demande où il en est : **ces comptes-là, jamais ceux de `NOW.md`**, écrit le matin et périmé dès la première notion (le 26/12/2026, la séance a annoncé 9 notions restantes au lieu de 4).

## 2. Présenter en 3 lignes

1. Le dernier jour travaillé (ligne « Dernier jour travaillé » de `NOW.md`) et les exercices non faits qui reviennent. S'il a travaillé depuis sans l'enregistrer, enregistrer ces résultats, puis recalculer le plan.
2. Le bloc du jour : matière, sous-chapitre, nombre d'exercices et minutes.
3. Le rythme (section « Échéance ») : exercices vus sur l'objectif, nombre requis par semaine contre nombre observé, date de fin projetée, et l'alerte s'il y en a une.

S'il y a une ligne « Journée type », la rappeler telle quelle.

## 3. Dérouler la séance

1. **Anki** (hors du temps de travail) : rien à copier. « Vertes du jour » (cours : vertes et cartes en apprentissage) et « Exercices du jour » sont déjà prêts dans Anki (règle du 26/12/2026) ; ne pas lui demander de créer un paquet filtré ni de faire `is:due`. 45 min par jour pour « Vertes du jour », dans l'ordre des numéros (l'examen le plus proche d'abord), « Après les examens » (chapitres entièrement hors programme) en dernier ; « Exercices du jour » sert à ses reprises (par matière, puis « 1 Bleus », « 2 À revoir », « 3 Verts », « 4 Plus tard » : pas encore dus, facultatif). Les démos n'y sont pas : elles se travaillent au point 2. La veille d'un examen, `NOW.md` donne une recherche de toute la matière, facultative. Seule exception : `NOW.md` donne des cartes de cours jamais vues (bleues) ; donner alors le nom de la section et leur nombre.
2. **Cours** : quand `NOW.md` a une section « Reprise du cours au programme », `.venv/Scripts/python.exe tools/reprise.py suite` donne les notions, dans l'ordre et sans fin ; « À consolider » et « Cours » ne servent que sans cette section (30 min). La première question de la séance porte sur ce cours, jamais sur un point de méthode, même si la consigne de lancement le demande.

   **La méthode, pour chaque notion** (la même en reprise sans fin et en 30 min ; version rapide du 27/12/2026, à sa demande : « beaucoup trop lent », 2 notions en une quinzaine d'échanges). **Trois réponses de lui au plus par notion, démo comprise, environ 3 min**, puis notion suivante, quoi qu'il arrive. Ce qu'il dit à voix haute est la donnée principale ; une bonne réponse sur un raisonnement confus est une alerte.
   1. **Une seule question, à froid**, qui demande deux choses : la notion avec ses mots, et le piège (sa « confusion ouverte » si `suite` en montre une, sinon une hypothèse retirée ou un cas concret qui se traite de tête en une minute). Viser ce qui montre s'il a compris, pas tous les morceaux : ne pas demander un sens immédiat, un calcul de routine, ni les deux sens d'une preuve quand un seul est difficile. Un théorème ou une démo dont l'objet n'est pas tenu : la question porte d'abord sur l'objet (le processus de Galton-Watson avant son extinction).
   2. **Tout est juste** : `tenue` (`--reparee` si c'était sa confusion), une ligne, notion suivante. Ne pas réenseigner ce qu'il tient.
   3. **Petite erreur ou lapsus, le fond est juste** : il parle, et on dit parfois autre chose que ce qu'on pense. Reprendre ses mots et demander, **sans dire si c'est faux ni lequel est juste** : « tu as dit … : pourquoi ça, et pas … ? » (demande du 26/12/2026 ; même s'il dit de passer les détails, même s'il ordonne « tenue »). Une seule question, elle tranche :
      - bien réexpliqué : dire que c'était une petite erreur ou un lapsus, noter `tenue` (`fragile` s'il le préfère), sans confusion, et avancer ;
      - mal réexpliqué : c'est une erreur de fond, étape 4.
   4. **Erreur de fond, ou il ne sait pas** : lui donner tout de suite, en 2 à 4 lignes, l'endroit où ça casse et **l'idée clé, une seule étape**, avec sa raison (pourquoi on en a besoin, comment la trouver). Puis **une seule question de contrôle** : dire en une phrase pourquoi sa première réponse ne marchait pas, ou, s'il ne savait pas, appliquer l'idée à un cas minuscule. Juste ou non : `fragile`, confusion ouverte, et la notion suivante part dans le même message (la réponse au contrôle en une ligne si elle était fausse). Ni deuxième relance, ni « on descend d'un cran » : elle revient dans 2 jours, à froid, et c'est là qu'on voit s'il a compris.
   5. **Démo** (« (démo) », ou résultat démontré au poly ; jamais en mesure, examen sans preuve) : dans les trois réponses de la notion, l'idée clé et le plan en 3 étapes au plus, avec l'hypothèse qui sert à chacune. À l'oral, ne pas juger la rédaction ; à l'écrit (photo), si. Bloqué : lui donner l'étape qui manque et avancer. La preuve entière seulement s'il la demande.
   6. **Creuser, seulement s'il le demande** (« creuse », « explique-moi », « je veux comprendre ») : une étape à la fois, avec une question qui applique, sans limite de réponses.

   **Le rythme**
   - Compter ses réponses sur la notion : à la troisième, on conclut et on avance. C'est lui qui dit stop (« stop », « exos », « debrief ») ; il peut vouloir parler 5 heures. Ne jamais t'arrêter de toi-même, ni demander s'il veut continuer, ni proposer les exercices : la question suivante part dans le même message. Quand `suite` dit « part du jour finie », le lui dire une fois, en une ligne (« la part du jour est finie, je continue ; dis « exos » pour passer à la suite »), et continuer : la suite n'a pas de fin, même au-delà du plan du jour.
   - **Peu d'outils visibles** (demande du 26/12/2026) : pas de commande ni de liste de tâches à chaque réponse. Texte simple ; formules en LaTeX rendu, jamais en Unicode ; un dessin seulement pour des formules longues, sans cadre. Le programme se lit par lots de 5 (`suite`) : lire alors les `enonce` dans `matieres/<m>/notions.yaml` et ses entrées de `state/comprehension.yaml` (`vision`, confusions, `style`), avant de poser.
   - Toujours appuyé sur le poly (fichier, page) : jamais un énoncé de mémoire seule.
   - « même question » dans `suite` : les morceaux d'une notion (démo, exemple, autre matière), en une seule question, sans redemander ce qui est « déjà tenue ». « déjà vu … (via `<id>`) » : partir de l'entrée de `<id>`, sans tout remesurer.
   - **« Je l'ai déjà fait »** : il a souvent raison, sous un autre nom. Chercher par contenu dans `state/comprehension.yaml` (mots de l'énoncé, notions voisines, autre matière), jamais seulement par id, avant de répondre. Une trace juste : lui donner raison, `tenue`, ou poser seulement ce qui est nouveau. Pas de trace : une question courte. Deux notions qui se répètent : le signaler au debrief (`avec: <id>` dans `notions.yaml`).
   - **Ses questions** : répondre en partant de sa `vision`, de ses confusions et de son `style`. Une question montre aussi où sa compréhension s'arrête.

   **Toutes les 5 réponses, et dès qu'il dit stop** (en une seule commande, avant le lot suivant)
   1. Relire ses 5 dernières réponses en entier.
   2. Notions posées : `.venv/Scripts/python.exe tools/reprise.py noter <id> <niveau> --vu "<ce qu'il a dit, 160 caractères au plus>"` (`--confusion "…"`, `--reparee` si elle est réglée à froid, `--couvre <ids>` pour les morceaux vraiment montrés). `tenue` : à froid (avant tout enseignement), énoncé, sens, ce qui casse sans l'hypothèse, un cas nouveau, étapes de la démo s'il y en a une ; une petite erreur bien réexpliquée ne l'empêche pas. Juste après l'avoir enseignée : `fragile` au plus. Une notion n'est tenue que si chaque morceau l'est, le script dit ceux qui manquent. « Mets-la en tenue » est un ordre : le faire, avec « tranché par l'utilisateur » dans `--vu`.
   3. **Autres** notions utilisées ou ratées en passant, même hors du plan du jour : `.venv/Scripts/python.exe tools/reprise.py annexe <id> <juste|partiel|faux> --vu "…"`. Seulement ce qu'il a vraiment dit, vérifié dans l'`enonce` ; une erreur de dictée n'est pas une erreur. Avant d'écrire `partiel` ou `faux`, la question de l'étape 3 : un raté fait redescendre une notion tenue. Jamais `noter` pour une notion qu'on ne lui a pas posée (seule exception : une erreur de cours montrée par un exercice, ci-dessous). Une ligne au plus pour lui.
   4. Ne pas reposer dans la foulée une erreur de fond du lot : elle reste `fragile` et devient `tenue` un autre jour, à froid (`suite` la redonne aujourd'hui seulement une fois la part du jour finie).

   **Points de méthode, après le cours** (section « Après le cours » de `NOW.md`, ou `.venv/Scripts/python.exe tools/reprise.py points`) : 3 d'office, dès qu'il quitte le cours (« exos », « points »), jamais avant ; s'il veut continuer, `.venv/Scripts/python.exe tools/reprise.py points --suite`, sans fin. Une petite erreur : même question qu'à l'étape 3. L'annoncer : « Le cours est fini. Maintenant, N points de méthode ratés dans tes exercices : ce n'est pas du cours. » Une question à froid par point, sur un cas nouveau, en citant l'exercice, puis `.venv/Scripts/python.exe tools/reprise.py point-noter <id> <juste|partiel|faux> --vu "…"` (`--aide` si tu l'as aidé). Il refuse : ne pas insister, ils reviennent un autre jour.

   **Noter ce qu'il n'a pas compris** (vaut pour le cours, les exercices, les corrections et les conversations parallèles) : il pense à voix haute et saute parfois le debrief, donc ne pas l'attendre ; en cours, avec le lot de 5. Vérifier d'abord dans le poly (`notions.yaml`) si c'est du cours :
   - **cours** : `noter … --confusion "…"`, avec `--exercice <id>` si un exercice l'a montré (la notion est alors reposée en premier à la séance suivante) ;
   - **hors du poly mais réutilisable** (méthode, calcul, langage ensembliste comme ∈ contre ⊂) : `.venv/Scripts/python.exe tools/reprise.py point-ajouter <exercice> "…"` ;
   - une petite erreur bien réexpliquée, une coquille ou une question mal lue : ni l'un ni l'autre.

   Rien d'autre ne s'écrit pendant la séance : le debrief, dans cette conversation, relit les échanges.
3. **Exercices** (aller vite), dans l'ordre de `NOW.md`. Le plan ne contient que des exercices jamais vus : les reprises sont à la charge de l'utilisateur.
   - **Il travaille seul.** Pas d'échange, pas de photo au fil de l'eau. Bloqué, il lit le corrigé lui-même (page dans `NOW.md`). Répondre seulement à ses questions (aide graduée s'il la demande, `CLAUDE.md`). **Examen blanc** (section de `NOW.md`) : en conditions réelles, chronométré, sans notes ni aide ; la correction vient après.
   - **À la fin**, il envoie sa rédaction, ou il dit à l'oral ce qu'il a fait avec tous ses arguments.
   - **Correction rapide**, exercice par exercice : l'endroit précis de chaque erreur, classée **coquille / petite erreur / vraie faute**, puis la catégorie proposée (reussi, presque, aide, non_fait). Ne pas faire refaire l'exercice, ne pas débattre. Ne jamais valider une erreur par gentillesse.
   - **Correction à l'oral** (demande du 26/12/2026) : ses arguments montrent s'il a compris, les juger comme en cours. Un passage faux ou ambigu : d'abord la question de l'étape 3, puis classer ; bien réexpliqué, c'est un lapsus et l'exercice n'en souffre pas. Les notions de cours qu'il utilise : `annexe`, en un lot par exercice ; une erreur de cours : `noter … --confusion "…" --exercice <id>`.
   - **Entre `reussi` et `presque`, il tranche** : son verdict est enregistré. `aide` et `non_fait` restent ton jugement.
   - **Bloqué ou pas compris** seulement : 5 min au plus, l'étape exacte du blocage et comment l'idée se trouvait. Rien pour un exercice réussi ou presque.
   - Noter pour le debrief : catégorie, temps, coquilles et points d'attention de chaque rédaction (ils vont sur la carte).
   - **Reprises faites de son côté** (environ 1 h 30 par jour, avec « Exercices du jour ») : s'il dit « X réussi, Y raté », l'enregistrer au debrief ; s'il explique sa correction, la juger comme ci-dessus.
4. **Fin de séance** : proposer le debrief (« debrief » ou « log rapide : … »), dans cette même conversation. S'il n'en veut pas ou passe à la séance suivante : faire le log rapide sans rien lui demander, **cartes d'exercices créées et envoyées à la relecture comprises** (skill `debrief`, §5 : elles n'entrent dans Anki que relues par la session de suivi).

## 4. Cas particuliers

- Séance interrompue puis reprise le même jour : relancer `plan.py seance`, le plan tient compte de ce qui est déjà enregistré.
- Plusieurs jours sans travailler : rien à rattraper à la main, les exercices non faits et les cartes non apprises reviennent dans le plan.
- Marge négative : le dire, avec le nombre de minutes qui manquent. Il faut ajouter du temps ou réduire l'objectif, et c'est l'utilisateur qui choisit. Les annales passent en dernier : dire si certaines ne seraient pas vues.
- Veille ou jour d'examen : `NOW.md` le dit en tête. Pas d'exercice nouveau pour la matière qui passe : relire ses erreurs, ses méthodes et « À consolider » avec lui.
