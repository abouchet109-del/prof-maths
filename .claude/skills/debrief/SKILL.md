---
name: debrief
description: "Fin de séance de maths (L3) : enregistre le résultat de chaque exercice, met à jour sur preuve la compréhension des notions travaillées, crée les cartes d'exercices et de prérequis, puis écrit le bilan réel dans le journal et fait le commit. Ne prépare pas la séance suivante. À utiliser quand l'utilisateur dit « debrief », « on débriefe », « fin de séance », « j'ai fini », ou colle ses résultats d'exercices. Variante sans questions : « log rapide : … »."
---

# Debrief de fin de journée

- **Durée** : 15-20 min, en plus du temps d'exercices et de cours du jour.
- **Modèle** : celui de la séance, sans en changer (`CLAUDE.md`, « Modèles »). Une confusion de fond qui résiste : la noter dans `confusions` et proposer d'ouvrir la prochaine séance en Opus.
- **Python** : `.venv/Scripts/python.exe`, depuis la racine.
- **Principe** : le code calcule (états, reprises, déverrouillage des catégories), Claude juge ; entre `reussi` et `presque`, l'utilisateur tranche. `reussi` = fait **seul, sans corrigé**, jusqu'au bout. De même, un niveau de compréhension ne monte que sur preuve.
- **Formats** : `docs/FORMATS.md`, à n'ouvrir qu'en cas de doute (« Modèle de compréhension » pour `comprehension.yaml`).

## 0. Log rapide (pas de questions)

À sa demande, ou quand il finit sans vouloir de debrief. Enregistrer les résultats déclarés (§2) et **créer quand même les cartes d'exercices** (§4, règle du 26/12/2026 : jamais remises au debrief suivant), sans poser de question. Si la séance a eu lieu dans cette conversation, mettre à jour `comprehension.yaml` d'après les échanges (§3, sans question) ; sinon, n'y rien changer. Puis les cartes dans Anki, le bilan réel et le commit (§5). Commit `debrief: <date> (log rapide)`.

## 1. Rassembler (lecture minimale)

1. `NOW.md` (écrit par `plan.py seance` au début de la séance) : les exercices prévus, le cours, « À consolider », les cartes.
2. Pour chaque exercice fait : son entrée dans `matieres/<m>/exercices.yaml` (recherche par `id`, pas le fichier entier), champs `enonce`, `methodes`, `notions`, `corrige`.
3. Les entrées de `state/comprehension.yaml` des notions travaillées (commande du skill `seance`, §3), et `style`.

## 2. Résultats des exercices

Demander, en un seul message, pour chaque exercice du plan : le niveau, le temps passé, et en une ligne ce qui a bloqué.

| Niveau | Quand |
|---|---|
| `reussi` | seul, sans indice ni corrigé, rédaction complète |
| `aide` | réussi après un indice, un coup d'œil au corrigé ou au cours, ou une aide de Claude |
| `presque` | l'idée est là, mais une erreur ou un trou que l'on n'a pas su combler |
| `non_fait` | ouvert, mais bloqué dès le début |

**Un exercice du plan pas commencé n'est pas enregistré** (règle du 09/11/2026) : le bilan le marque « non fait, reporté automatiquement » et il revient au prochain plan. L'enregistrer en `non_fait` baisserait son niveau et le compterait comme fait.

- **Qui tranche** : la correction rapide de sa rédaction a eu lieu en séance (skill `seance`). Claude propose la catégorie ; **entre `reussi` et `presque`, l'utilisateur tranche** et son verdict est enregistré, avec `--note "tranché par l'utilisateur (Claude : presque) ; <coquille>"` s'il diffère. `aide` et `non_fait` restent le jugement de Claude.
- **Reprises faites de son côté** (le plan n'en donne plus) : il déclare seulement « réussi » ou « raté ». Réussi : `reussi` ; raté : `aide --aide 4`. Sans rédaction ni explication à l'oral, pas de vérification.
- **Corrigés** : ne jamais présenter une solution comme sûre si `corrige.statut` vaut `absent` ou `verifie`, ou si on l'a reconstituée. La donner avec la mention « vérifiée par Claude, à confirmer », et toute étape douteuse signalée comme telle. Un corrigé officiel peut être faux : en cas de désaccord, le dire.
- **Enregistrer** chaque résultat, une commande par exercice : `.venv/Scripts/python.exe tools/resultat.py ajouter <id> <reussi|aide|presque|non_fait> --aide <0-4> [--note "<ce qui a bloqué>"] [--date AAAA-MM-JJ]`. Le palier `--aide` suit `CLAUDE.md` (0 = seul ; 1 question qui oriente ; 2 méthode ; 3 étape clé ; 4 solution). Le script refuse un doublon et donne l'id d'origine.
  - **Exercice à plusieurs questions** : ajouter `--questions "Q1=reussi,Q2=presque,Q3=non_fait"`. Le résultat global reste le jugement d'ensemble (s'il est omis : le moins bon des questions) ; `reussi` seulement si toutes les questions le sont.
  - **Point de blocage, obligatoire pour chaque question non réussie** : `--point "Q2=<ce qui a bloqué ou ce qu'il reste à écrire, 12 mots au plus>"`, répétable. Même pour un accroc léger (notation, justification oubliée) : le dire avec « léger : ». C'est ce qu'il relira avant l'examen. Le niveau de chaque question suit les mêmes règles que celui d'un exercice.
  - La **première** tentative détaillée liste **toutes** les questions de l'exercice, réussies comprises. Une reprise partielle ne liste que les questions refaites ; les autres gardent leur niveau.
  - **Exercice déjà enregistré sans détail** (résultat global) : le code garde un `reste` à l'ancien niveau tant que tout n'est pas détaillé. Si la liste donnée couvre tout l'exercice, chaque question vérifiée sur une rédaction, ajouter `--complet` : le `reste` disparaît. Jamais `--complet` pour une question non vérifiée.
  - Le script refuse `reussi` avec un palier d'aide, `aide` sans palier, et un deuxième résultat du même exercice le même jour.
  - Étiquettes : celles de l'énoncé (`Q1`, `Q2a`…), réutilisées à l'identique d'une séance à l'autre. Pour une partie de question qu'on peut refaire seule, `Q1-directe`, `Q1-reciproque` : écrire alors toutes ses parties ; elles remplacent `Q1`.
  - Ne jamais éditer `state/resultats.yaml` à la main, ni réécrire une ancienne ligne.

- **Point de méthode à reposer** (règle du 25/12/2026 ; ne pas redoubler ce qui a été noté en séance : `tools/reprise.py points --tous`) : pour un exercice non réussi seul, trier la cause du blocage.
  - Elle vient du **cours** (définition, théorème, hypothèse) : `confusions` de la notion (§3), avec une `preuve` du jour `source: exercice` : le plan la repose en premier à la séance suivante.
  - C'est une **méthode ou un calcul réutilisable, absent du poly** (ex. produit des impairs, bornes d'un changement de variable) : `.venv/Scripts/python.exe tools/reprise.py point-ajouter <exercice> "<ce qu'il faut savoir faire>" [--question Q2]`, 2 par exercice au plus, aussi en log rapide. Il sera reposé à froid après le cours, jusqu'à être acquis.
  - Coquille ou détail propre à l'énoncé : ni l'un ni l'autre, le `--point` du résultat suffit.

## 3. Évaluer la compréhension

1. **Pour chaque notion travaillée** (cours, « À consolider », notions des exercices faits), relire dans la conversation ce qu'il a dit : ses explications, ses questions, ses raisonnements en exercice, les aides qu'il a demandées, et pour chaque exercice non réussi seul la **cause du blocage** trouvée en séance (notion pas tenue, lien pas fait, méthode pas reconnue : elle va dans `confusions` ou `liens_manquants`) et ce qu'il a dit en retenir. Ses questions ne donnent pas de cartes : elles montrent où sa compréhension s'arrête.
2. **Fixer le niveau** par la table de `docs/FORMATS.md` (inconnue, recitee, fragile, tenue, reliee). Monter seulement sur preuve ; ce qu'il a bien expliqué juste après qu'on le lui a enseigné vaut au plus `fragile` ; `tenue` exige une preuve à froid. Descendre dès qu'une preuve contredit. Une bonne réponse sur un raisonnement confus est `fragile`. Une notion de la « Reprise du cours » reçoit toujours une preuve datée du jour (`source: cours`), juste ou non : c'est ce que le plan compte. Celles notées en séance (`tools/reprise.py noter`) ont déjà leur preuve : ne pas la doubler, compléter seulement `vision`, `liens` et confusions. Une notion seulement utilisée en passant (`source: annexe`) n'a pas été posée : ne pas lui ajouter de preuve `cours`. Noter ici ce qui ne l'a pas encore été (relecture du dernier lot, skill `seance`).
3. **Coquilles et incompréhensions liées au cours** (règle du 12/11/2026 ; sauf celles déjà réexpliquées en séance) : pour chaque coquille, point d'attention ou incompréhension de la séance qui vient d'une notion du cours (pas une simple faute de frappe), une question courte qui la teste : un cas nouveau, une hypothèse retirée, « pourquoi ». Une à la fois, sans indice. Juste : le point est réglé, et le niveau monte seulement si c'est une preuve à froid. Faux ou flou : la bonne réponse en 2 à 4 lignes, appuyée sur le poly, et la confusion va dans `confusions` (`ouverte`) de la notion, dont le niveau descend. Le niveau se met à jour dans les deux cas (point 5).
4. **Au plus 3 autres questions**, et seulement là où la preuve manque pour trancher (entre deux niveaux, ou une confusion à confirmer). Écrire d'abord les points attendus dans le journal, puis une question par message, sans indice : application à un cas nouveau, « pourquoi », hypothèse retirée, lien avec une autre notion. Après la réponse : ce qui est juste, ce qui manque, la bonne réponse en 2 à 4 lignes, appuyée sur le poly (fichier, page), jamais de mémoire seule.
5. **Mettre à jour `state/comprehension.yaml`** (une entrée par notion travaillée) : `niveau`, `vision` (ses mots, 1-2 lignes), `liens` et `liens_manquants`, `confusions` (nouvelle : `ouverte` ; `reparee` seulement sur preuve à froid), une `preuve` par élément décisif (6 au plus, les plus récentes), `maj` ; `style` si la séance a appris quelque chose sur sa façon de raisonner (6 lignes au plus).
6. **Une confusion** ne donne pas de carte : elle va dans `confusions`, et la notion est reposée dans le cours, sur ce point précis (`reprise.py suite` l'affiche). `state/a_revoir.yaml` ne sert plus : les paquets du jour se font seuls (26/12/2026).

## 4. Cartes

1. **Prérequis L1-L2 révélé** (point d'ECG ou de L1-L2 qu'il ignore) : d'abord chercher les cartes existantes (`cartes.yaml` par `notion:` et mot-clé ; anciennes cartes : `couverture.yaml` puis recto dans `inventaire/anki/notes.jsonl`, plus une recherche par mot-clé ; on ne compare que le recto). S'il n'y en a pas : créer une notion `type: prerequis` (`<préfixe>-p-NNNN`, `requis_par: [<exercices ou notions>]`, au sous-chapitre où elle sert) puis sa carte (tag `prerequis-l1l2`, `notion:` = cette notion, question précise au recto, verso court, source). Dans `comprehension.yaml` : niveau `inconnue`. Format : `docs/FORMATS.md`.
2. **Cartes d'exercices** (une par exercice **nouveau, réussi ou pas** : règle du 12/11/2026). Format et exemple : `docs/FORMATS.md`, « Cartes d'exercices ».
   - **Lesquels :** tout exercice fait pour la première fois aujourd'hui, `reussi` compris ; `non_fait` seulement s'il a été travaillé et le corrigé vu. Une reprise ratée sans carte : la créer.
   - **Doublon :** chercher dans `matieres/<m>/cartes.yaml` une carte avec `exercice: <id>`. Une seule carte par exercice.
     - Elle existe : si l'erreur du jour est nouvelle, compléter son verso (ligne « Piège », ou la correction si elle était incomplète), puis `.venv/Scripts/python.exe -I tools/anki.py --reexporter <id>` (§5). Le noter dans `## Mises à jour`.
     - Elle n'existe pas : la créer en fin de `cartes.yaml` avec `id: ex-<id exercice>`, `exercice`, `notion` (notion principale de l'exercice), `chapitre` (exactement celui des cartes de cours : l'export la range dans le sous-paquet `<chapitre>::Exercices`), `priorite: 1`, `tags: [exercice]`.
   - **Recto :** `Exo <id> : <titre>`, l'énoncé (condensé s'il est long, mais avec toutes les hypothèses et tous les symboles introduits), puis « Méthode ? Étape clé ? ».
   - **Verso :** l'idée clé en une ligne (comparée à ce qu'il a dit retenir en séance : si sa formulation est juste et plus parlante, la reprendre ; la justesse vient du corrigé, jamais de sa formulation) ; la **correction complète** (toutes les étapes rédigées, fidèle au corrigé officiel) ; le piège de l'exercice ; **Coquilles / points d'attention** : celles relevées à la correction rapide de sa rédaction (coquilles, justifications oubliées, notations risquées), « aucune » si elle était propre ; la référence du corrigé (fichier, page) dans `source`.
   - **Justesse à 100 % :** le verso se rédige à partir du **corrigé officiel**, page du PDF ouverte (texte dans `bibliotheque/_texte/`, ou image avec `tools/rendre_page.py`). Un corrigé officiel peut être faux : le vérifier. Statut `verifie` : partir de la solution de `matieres/<matière>/corriges.md` (même méthode), en la revérifiant ; une erreur se corrige là, puis `tools/corriges.py`. Statut `absent` : résoudre l'exercice soi-même, vérifier chaque étape, et écrire dans `source` « Pas de corrigé officiel : vérifiée par Claude, à confirmer ». Ne jamais écrire un verso de mémoire.
   - **Méthode du corrigé officiel, étapes justifiées (règle du 07/12/2026, détail : `docs/FORMATS.md`) :**
     - Suivre la méthode du corrigé officiel, dans son ordre. Compléter les étapes qu'il saute, chacune marquée *(ajout)*. Une autre méthode vient seulement après, sous **Autre méthode :**, jamais à la place.
     - Chaque étape finit par sa raison entre parenthèses : définition, proposition ou théorème du poly, nommé comme sur la carte de cours et avec son numéro s'il en a un, ou l'hypothèse de l'énoncé utilisée.
     - Pour un théorème appliqué, lister ses hypothèses et vérifier chacune (✓). Aucun « donc » sans raison, aucun « clairement ».
     - Avant l'export, relire le verso étape par étape : une étape sans raison est à compléter.
   - **Lisible comme le corrigé d'un prof (règle du 01/01/2027, exemple à suivre : `docs/FORMATS.md`) :** un titre par question, une idée par étape, des phrases complètes et courtes, les deux sens d'une équivalence ou d'une double inclusion séparés ; tout calcul à deux signes `=` ou plus en bloc aligné, un signe par ligne, 40 caractères affichés au plus. Aucun style à écrire : `tools/mise_en_forme.py` pose les encadrés et les retraits à l'export. Puis `.venv/Scripts/python.exe tools/voir_cartes.py <ids>` : couper ce qu'il signale trop large, énoncé compris.
   - La carte ne remplace pas la reprise sur papier : elle est à sa charge, le plan ne la programme pas.
3. Maths en `\( … \)`, texte YAML entre apostrophes ou en bloc `|`. **Ne jamais** réorganiser le planning à la main : c'est le rôle de `plan.py`.

**Journal** (`journal/<date>.md`, points attendus écrits avant toute question) :

```markdown
# <date> (<jour>)
## Séance
- prévu : <n> exercices, cours <notions> · fait : … · temps réel : …
## Résultats
- <id exercice> : <niveau> · <temps> min · <ce qui a bloqué>
## Compréhension
- `<id notion>` <titre> : <ancien> → <nouveau> · <pourquoi, la preuve en une ligne>
### Questions (points attendus écrits avant)
- Q1 <question> → <points attendus> · réponse : <juste/partiel/faux, ce qui manquait>
## Mises à jour
```

## 5. Bilan réel et commit (une commande à la fois, depuis la racine)

Le debrief ne régénère aucun plan. Il écrit ce qui s'est réellement passé.

1. Cartes nouvelles (prérequis et cartes d'exercices, s'il y en a) : `.venv/Scripts/python.exe tools/anki.py` (pour une carte déjà exportée et corrigée : `.venv/Scripts/python.exe -I tools/anki.py --reexporter <ids>`), puis importer le paquet indiqué par la sortie, sur ce PC seulement : `.venv/Scripts/python.exe tools/anki_connect.py importer anki/paquets/<fichier>.apkg` (Anki ouvert). **Les nouvelles cartes d'exercices ne partent pas** (demande du 27/12/2026) : le script les garde en attente, la session de suivi les relit puis les importe (§5, point 6). Ne jamais utiliser `--relues` ni écrire `relue` soi-même. Demander à l'utilisateur de synchroniser Anki (pour que le bilan lise les cartes apprises).
2. Bilan réel : `.venv/Scripts/python.exe tools/plan.py bilan`. **Recopier la sortie telle quelle** dans `journal/<date>.md`, sous `## Bilan réel` (ne rien recalculer de tête). Elle donne :
   - les exercices prévus contre faits (les non faits sont reportés automatiquement : ils reviennent au prochain plan) ;
   - les cartes apprises dans la séance, lues dans Anki (ou « Anki fermé » : non relevées) ;
   - la marge recalculée.
3. `.venv/Scripts/python.exe tools/check.py`. **Pas de commit tant qu'il échoue.**
4. `git add` avec des chemins explicites : `journal/<date>.md`, `state/comprehension.yaml`, `state/` (dont `a_revoir.yaml`, `points.yaml`, `seance.yaml`), `matieres/*/cartes.yaml` et `notions.yaml` touchés, `anki/registre.csv`, `NOW.md`.
5. `git commit -m "debrief: <date>"`, un seul commit, puis `git push`.
6. **Envoyer les cartes d'exercices à la relecture**, après le push : `SendMessage` à la session de suivi, celle qui a lancé cette séance (sur ce PC : « Cloner repo GitHub prof math », trouvée avec `list_sessions`). Donner les ids des cartes en attente (`.venv/Scripts/python.exe tools/anki.py --dry-run`), et pour chaque exercice ce qu'il a vraiment dit ou écrit et ses erreurs : elle n'a pas vu la conversation. Dire à l'utilisateur, en une ligne, que N cartes sont en relecture. Pas de session de suivi (autre PC) : le lui dire, les cartes attendent qu'une session Opus fasse « Relire les cartes d'exercices ».

## 6. Clore (3 à 5 lignes)

- Les résultats du jour et les changements de niveau de compréhension (et les confusions ouvertes ou réparées).
- Ce qui est passé `acquis` ou `maitrise`, et la catégorie qui s'est ouverte, s'il y en a une.
- Le bilan réel : exercices reportés, cartes apprises, marge.
- Rappel : synchroniser Anki (et importer le paquet, si Anki était fermé). La prochaine séance commence par « on commence » : le plan se calcule à ce moment-là.

## 7. Relire les cartes d'exercices (session de suivi, Opus ; pas la séance)

Demande du 27/12/2026 : aucune nouvelle carte d'exercice n'arrive dans Anki sans cette relecture. `git pull --ff-only`, puis `.venv/Scripts/python.exe tools/anki.py --dry-run` donne celles qui attendent. Pour chaque carte :

1. **Refaire l'exercice** à partir de l'énoncé (`exercices.yaml`, et le PDF s'il est sur ce PC) avant de lire le verso. Un calcul (intégrale, loi, constante, espérance) : le contrôler aussi par un petit script.
2. **Le corrigé** : ouvrir la page de `corrige.ref` (`tools/rendre_page.py`), ou la section de `corriges.md`. La carte suit sa méthode, dans son ordre. Un corrigé officiel faux est corrigé à l'endroit précis, et dit.
3. **Le recto** : même énoncé, toutes les hypothèses, tous les symboles définis.
4. **Le verso, étape par étape** : juste, sans étape sautée, chacune avec sa raison ; hypothèses des théorèmes vérifiées ; cas limites (division par zéro, bornes, ensemble vide, inégalité stricte ou large) ; piège vrai ; points d'attention qui correspondent à ses erreurs du jour.
5. **La forme** : `docs/FORMATS.md`, « Cartes d'exercices » ; pas de `<` ni `>` dans une formule (`\lt`, `\gt`). Lancer `.venv/Scripts/python.exe tools/voir_cartes.py <ids>` et **regarder chaque image** (Read) : aérée, rien de trop large ni en erreur ; sinon la reprendre.
6. Corriger dans `cartes.yaml` (et dans `corriges.md`, puis `tools/corriges.py`, si l'erreur en vient).

Ensuite : `.venv/Scripts/python.exe tools/anki.py --relues <ids>` (seulement celles vraiment relues), importer le paquet, `check.py`, commit `cartes: relecture du <date>`, push. Dire à l'utilisateur combien de cartes sont parties et, en une ligne chacune, celles qui étaient fausses.
