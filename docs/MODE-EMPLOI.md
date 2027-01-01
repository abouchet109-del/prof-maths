# Mode d'emploi

## Ce que fait le système
- **Exercices :** 667 exercices (TD, DM et annales de Paris Cité, complétés par l'UVSQ), classés par sous-chapitre en vital, important, secondaire et exotique.
  - Le plan te fait voir une fois chaque exercice des TD de Paris Cité au programme, puis les annales, chaque matière avant la veille de son examen. Un exercice déjà vu ne revient pas dans le plan : tes reprises sont à ta main, avec les cartes d'exercices.
  - L'annale la plus récente de chaque matière est gardée pour un examen blanc chronométré, 4 à 2 jours avant l'examen.
- **Suivi :** chaque résultat est enregistré (`reussi`, `aide`, `presque`, `non_fait`) et le calcul est automatique. Le profil est suivi par matière, par sous-chapitre et par méthode.
- **Cours et Anki :** les cartes suivent les polys de Paris Cité, prérequis de L1-L2 compris. Elles sont rangées dans `tg::Maths::L3 Paris Cité::<matière>::<chapitre>::Cours`. Tes paquets ECG ne sont pas modifiés.
- **Planning :** topologie le 07/01, modélisation le 11/01, mesure le 12/01, proba le 13/01. Ta journée type, à partir du 27/12 : Anki 45 min, cours 1 h 15, exercices nouveaux 2 h 30, reprises de ton côté 1 h 30. Si tu fais moins un jour, le reste se redistribue. Cours : chaque notion du programme doit être tenue avant l'examen de sa matière, topologie d'abord.
  - Veille d'un examen : pas d'exercice nouveau dans cette matière, relecture des erreurs et des méthodes.
  - Jour d'examen : 3 h de travail, sur les autres matières le 07/01, en révision de l'examen du lendemain le 11 et le 12/01.

## Une séance (n'importe quel jour, à n'importe quelle heure)
1. **Garde Anki ouvert**, avec AnkiConnect, et synchronisé. Le plan lit dans Anki les cartes que tu as vraiment apprises.
2. **Dis « on commence »** dans une nouvelle conversation Claude, ouverte dans le dossier `prof-maths`, avec Sonnet, effort high (Opus, effort high, le jour d'un examen blanc). Garde le même modèle jusqu'au debrief. Claude écrit `NOW.md` pour maintenant. Un jour `off` du calendrier ne bloque rien, et ce que tu n'as pas fait revient tout seul.
3. **Anki** (hors du temps de travail) : 45 min, rien à trier ni à copier, les paquets se refont seuls chaque jour. Suis les numéros : l'examen le plus proche d'abord, « Après les examens » (chapitres entièrement hors programme) en dernier. Les démos n'y sont pas, tu les travailles pendant le cours.
   - Carte d'exercice : le recto donne l'énoncé, cherche par où l'attaquer avant de retourner la carte.
   - « Vertes du jour » (cours à revoir et cartes en apprentissage, par matière puis par chapitre) et « Exercices du jour » (tes exercices au programme des examens, par matière ; les autres restent dans leur paquet) ; clique sur une matière pour tout faire, ou sur un chapitre. Pour les exercices, clique plutôt sur un sous-paquet : « 1 Bleus » (jamais faits dans Anki), « 2 À revoir » (en apprentissage), « 3 Verts » (à réviser aujourd'hui), « 4 Plus tard » (déjà vus, leur date n'est pas arrivée). Une carte qui y est n'entre pas dans un autre paquet filtré. À la main : Outils → Refaire les paquets du jour. Première fois sur un PC : `.venv/Scripts/python.exe tools/anki_connect.py installer-module`, puis relancer Anki.
4. **Cours :** sans fin, c'est toi qui dis stop. Pour chaque notion, trois réponses au plus : une question à froid (tes mots et le piège) ; si ça casse, Claude te donne l'idée clé en quelques lignes, une question de contrôle, et on avance, la notion revient deux jours plus tard. Dis « creuse » pour prendre ton temps sur une notion. Une petite erreur ou un lapsus : Claude te demande « pourquoi ça, et pas ça ? » sans dire lequel est juste ; ta réponse tranche entre tenue et fragile. Toutes les 5 réponses, il relit et note aussi les notions dont tu as parlé en passant. « Mets-la en tenue » est respecté. « Où j'en suis ? » donne le compte du moment. Les points de méthode de tes exercices viennent après, annoncés.
5. **Exercices :** dans l'ordre de la liste ; le PDF et la page sont indiqués. Tu travailles seul. Bloqué, tu lis le corrigé, ou tu demandes une aide graduée (dès le premier indice, l'exercice compte comme `aide`). À la fin, tu envoies toute ta rédaction en une fois, ou tu expliques à l'oral ce que tu as fait avec tes arguments : Claude pointe chaque erreur et propose un résultat ; entre `reussi` et `presque`, c'est toi qui tranches.
6. **Pour finir (15-20 min) :** dis « debrief » (ou « log rapide : … », sans questions), dans la même conversation. Claude enregistre les résultats, met à jour ta compréhension, crée une carte par exercice nouveau, écrit le bilan réel dans le journal et fait le commit.
7. **Synchronise Anki** avant de fermer.

## Réglages Anki à faire une fois
- Importer les deux paquets `anki/paquets/prof-maths-2026-11-03.apkg` et `prof-maths-2026-11-03-2.apkg`, par double-clic.
- Sur le paquet `L3 Paris Cité`, ouvrir Options et mettre « nouvelles cartes par jour » à 0.
- Importer aussi le paquet des cartes d'exercices, `anki/paquets/prof-maths-2026-11-08.apkg` (sous-paquets `Exercices` de chaque chapitre).
- **Fusion de tes paquets `AoutLicenceMath` dans le paquet L3** (environ 420 notes), rangés par chapitre de Paris Cité. Changer de paquet garde l'historique de révision. Elle demande AnkiConnect et Anki ouvert. Deux commandes, depuis la racine du dépôt :
  - `python tools/anki_connect.py fusionner --dry-run` : montre combien de notes iront dans chaque paquet, sans rien toucher (marche Anki fermé).
  - `python tools/anki_connect.py fusionner` : fait la fusion. Un fichier d'annulation est écrit avant dans `anki/export/fusion-<date>.csv` ; pour revenir en arrière : `python tools/anki_connect.py annuler anki/export/fusion-<date>.csv`. Aucun paquet n'est supprimé. Les notes absentes de la couverture sont rangées d'après leur recto (`inventaire/anki/rattachement_ancien.yaml`, modifiable). Seules les notes hors de tous les chapitres de Paris Cité (connexité, calcul différentiel, interversion limite-intégrale) vont dans `Autres (AoutLicenceMath)` de leur matière.
- Avec le paquet L3 à 0 nouvelle carte par jour, une ancienne carte jamais apprise ne sortirait plus. `NOW.md` ajoute donc à la recherche « à apprendre » jusqu'à 10 anciennes notes du sous-chapitre du bloc (`nid:…`, toujours avec `is:new`), en plus des 20 cartes du système.
- **Chaque chapitre a deux sous-paquets** (depuis le 09/11/2026) : `Cours` (définitions, propositions, preuves) et `Exercices`. Pour réviser seulement ton cours, clique sur `<chapitre>::Cours`. Les cartes déjà posées dans un chapitre se rangent avec `python tools/anki_connect.py ranger` (`--dry-run` pour voir, annulation dans `anki/export/ranger-<date>.csv`) ; une carte prêtée à un paquet filtré est laissée : relance après avoir vidé le paquet filtré.
- AnkiConnect permet aussi d'importer en une commande : `python tools/anki_connect.py importer anki/paquets/<fichier>.apkg`.

## Fiabilité
- **Corrigés :** le corrigé officiel passe d'abord. Sinon, la solution porte la mention « vérifiée par Claude, à confirmer ». Un corrigé officiel peut lui-même être faux.
- **Énoncés :** les annales de Paris Cité ont été vérifiées sur les pages du PDF. Les autres énoncés le sont quand ils sont planifiés.
- **Cartes d'exercices :** la séance les écrit, la session de suivi (Opus) les relit et les corrige, puis les met dans Anki. Rien à faire de ton côté.
- **Cartes :** elles sont tirées des polys. Une partie a été relue contre la source ; si une carte te semble fausse, signale-la au debrief.

## Commandes utiles
À lancer depuis la racine du dépôt ; `python` désigne `.venv/Scripts/python.exe`.

| Commande | Effet |
|---|---|
| `python tools/plan.py seance` | plan de maintenant (`NOW.md`), à lancer en début de séance |
| `python tools/plan.py bilan` | bilan réel de la séance, à recopier dans le journal |
| `python tools/plan.py jour --date AAAA-MM-JJ` | simulation d'une date : affiche, n'écrit rien |
| `python tools/resultat.py profil` | profil de maîtrise |
| `python tools/check.py` | cohérence des données |
