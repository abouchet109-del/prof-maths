# Formats de données

Contrat commun aux agents et aux scripts. Tout est en UTF-8. Les chaînes contenant un antislash (LaTeX) s'écrivent entre apostrophes simples ou dans un bloc `|`, jamais entre guillemets doubles. Un identifiant ne change jamais une fois créé.

## Matières
`topologie`, `mesure`, `modelisation`, `proba`. Les sources de Paris Cité font foi ; celles de l'UVSQ complètent. En cas de doute sur ce qui tombe, les annales de Paris Cité priment.

## `matieres/<matiere>/exercices.yaml`

```yaml
- id: topo-td1-ex03                # <matiere courte>-<source>-ex<nn>[q<m>] ; court : topo, mes, mod, pro
  titre: 'Boules et équivalence des normes'
  enonce: |
    Texte complet de l'énoncé, en LaTeX ($...$), fidèle à la source.
  sources:                         # le même exercice vu ailleurs = une entrée de plus, pas un nouvel exercice
    - {etab: paris-cite, fichier: topologie/td/td1.pdf, page: 1, numero: 'Ex 3'}
  annale_prioritaire: false        # true pour toute annale de Paris Cité : jamais coupée du planning
  type_source: td                  # td|annale|dm|cours|tp
  annale: null                     # ou {nature: exam|partiel, annee: '2023-24'}
  disponible: true                 # false si la notion n'a pas encore été vue en cours (Paris Cité)
  sous_chapitre: null              # rempli à l'étape de classement (taxonomie du paquet Anki)
  methodes: []                     # ids de methodes, remplis à l'étape de classement
  notions: []                      # ids de notions
  importance: null                 # vital|important|secondaire|exotique, rempli à l'étape de classement
  justification: null              # pourquoi cette importance (annales concernées)
  difficulte: null                 # 1..3
  temps_min: null                  # estimation en minutes
  indice_tableur:                  # repris tel quel du tableur UVSQ s'il existe, sinon null
    importance: Vital
    difficulte: '★★'
    statut: Loin
    remarque: null
  corrige:
    statut: absent                 # officiel|verifie|absent
    ref: null                      # {fichier: ..., page: ...} si officiel (dans bibliotheque/) ou verifie (matieres/<matiere>/corriges.pdf, depuis la racine)
  qualite_extraction: ok           # ok|a_verifier : formule illisible ou énoncé douteux
```

`indice_tableur` vient du tableur d'un ami. Il ne garde que l'importance et la difficulté : ses statuts et remarques ne décrivent pas l'utilisateur et sont retirés par `tools/post_exercices.py`. Ce script calcule aussi `annale_prioritaire` : ne pas le remplir à la main, sauf pour une annale UVSQ jugée du même ressort qu'une annale de Paris Cité (mesure, 16/12/2026), que le script laisse à `true`.

Compléments issus du pilote :
- `annale.nature` : un contrôle continu vaut `partiel`.
- `type_source` et `annale` décrivent la source la plus prioritaire : annale de Paris Cité d'abord.
- `corrige.ref.page` peut valoir null ; sinon, c'est la première page de la solution. Un corrigé succinct reste `officiel`, avec `succinct: true` dans `ref`.
- Sous-questions : `q1`, `q2a`… Les exercices de Paris Cité restent entiers sauf si leurs questions sont réellement indépendantes.
- Exercices voisins sans être identiques : pas de fusion, à signaler dans le compte rendu.
- Énoncé absent de la source et reconstitué depuis un corrigé : `qualite_extraction: a_verifier`, avec le mot « reconstitué » dans `titre`.
- `qualite_extraction: a_extraire` et `enonce: null` : entrée UVSQ créée depuis un tableur ; son énoncé sera lu seulement si elle est planifiée.

Règles d'extraction :
- Un exercice à sous-questions indépendantes peut être découpé (`q1`, `q2`) ; sinon il reste entier.
- Ne jamais compléter ni corriger un énoncé : si une formule est illisible dans le texte extrait, ouvrir la page du PDF. Si le doute reste : `qualite_extraction: a_verifier`.
- Ne jamais rédiger de corrigé pendant l'extraction.

## `matieres/<matiere>/methodes.yaml` et `classement.yaml`

`methodes.yaml` : les méthodes types de la matière.

```yaml
- id: topo-m-01
  titre: 'Montrer qu''une partie est fermée par la caractérisation séquentielle'
  notions: [topo-n-0021]
  annales: 6                       # nombre d'exercices d'annales de Paris Cité qui l'utilisent
```

`classement.yaml` : un dictionnaire indexé par l'id d'exercice, fusionné ensuite par `tools/classement.py fusionner`.

```yaml
topo-td1-ex03:
  sous_chapitre: 'Chapitre 1 - Espace métrique > 1.3 Normes'
  methodes: [topo-m-01]
  notions: [topo-n-0012]
  importance: vital                # vital|important|secondaire|exotique
  justification: 'méthode présente dans 4 annales de Paris Cité'
  difficulte: 2                    # 1..3
  temps_min: 25
  doublon_de: null                 # id d'un exercice identique déjà classé : il ne sera pas planifié deux fois
```

Définitions :
- **vital** : indispensable pour réussir au moins correctement l'examen final ; méthodes récurrentes des annales de Paris Cité.
- **important** : fréquent ou très utile, sans être le cœur des sujets.
- **secondaire** : utile pour consolider, rarement décisif.
- **exotique** : peu classique ou difficile, ne tombe jamais ou presque aux examens.
- Une annale prioritaire reçoit aussi une importance : elle reste planifiée quoi qu'il arrive, mais son importance dit ce que sa méthode vaut pour le reste du classement.

## `matieres/<matiere>/notions.yaml`

Inventaire de ce qu'il faut savoir, relevé dans le cours.

```yaml
- id: topo-n-0012                  # <matiere courte>-n-<nnnn>, dans l'ordre du cours
  titre: 'Théorème de Bolzano-Weierstrass'
  type: theoreme                   # definition|theoreme|propriete|methode|demonstration|exemple|prerequis (voir plus bas)
  chapitre: 'Chapitre 3 - Espace compact'
  sous_chapitre: '3.1 Définitions et propriétés'   # section telle que dans le poly
  enonce: 'Énoncé bref et fidèle, en LaTeX, 2 lignes au plus.'
  source: {etab: paris-cite, fichier: topologie/cours/chap3-espaces-compacts.pdf, page: 3}
  essentiel: true                  # false pour un point marginal
```

### Notions de prérequis L1-L2 (`type: prerequis`)

Un prérequis L1-L2 (ni au programme d'ECG, ni dans le poly ; règle du 18/11/2026 : une carte AoutLicenceMath ou Centrale ne dispense pas d'un prérequis, elle peut seulement le couvrir) est une **notion** de `notions.yaml`, placée au sous-chapitre du poly où elle sert la première fois. Il n'y a plus de carte sans notion (hors cartes d'erreurs).

```yaml
- id: topo-p-0001                  # <préfixe>-p-NNNN (topo, mesure, mod, proba), numéro libre suivant
  titre: 'Extraction diagonale (procédé diagonal de Cantor)'
  type: prerequis
  chapitre: 'Chapitre 3 - Espace compact'          # le même que le champ `chapitre` de ses cartes (contrôlé par check.py)
  sous_chapitre: '3.2 Suites dans un espace métrique compact'   # existe dans le poly ou chez un exercice
  enonce: 'Énoncé bref, en LaTeX.'
  source: {etab: l1-l2}
  essentiel: true
  requis_par: [topo-td4-ex08]      # obligatoire, non vide : exercices (ou notions) qui l'utilisent
```

Dans un sous-chapitre, `plan.py` sert les prérequis avant les notions du poly : cartes (`ordre_cartes`), cours du jour, anciennes notes. Une carte prérequis ne sort donc ni avant son sous-chapitre ni en tête de matière. Les exercices du jour qui figurent dans `requis_par` ajoutent la notion aux sujets du jour (cartes à revoir) ; une notion de `requis_par`, même d'une autre matière, rattache aussi le prérequis à son sous-chapitre (règle (d) de « Modèle de compréhension »). Un prérequis n'entre dans aucun calcul d'exercices, de marge ou de feuille de route. Pour ajouter un prérequis : l'entrée à la fin de `notions.yaml`, `notion: <id>` sur ses cartes (tag `prerequis-l1l2`), éventuellement `couverture.yaml` pour les anciennes notes qui le couvrent (`anki_connect.py fusionner` les range dans le sous-paquet `::Cours` du chapitre, comme une notion du poly). Le référentiel de ce que l'utilisateur sait : ses paquets ECG `tg::Maths::1ere année` et `tg::Maths::2ere année ECG` (`anki_connect.ECG`), jamais modifiés.

**Notions tirées d'un cours UVSQ en attendant le poly** (règle du 09/12/2026, poly complet de mesure) : elles restent, rattachées (`chapitre`, `sous_chapitre`) au sous-chapitre du poly qui les recoupe, avec `couverte_par: <notion du poly>` quand la carte du poly dit la même chose ; leurs cartes gardent leur `chapitre` (sous-paquet Anki inchangé). Dans un sous-chapitre, `plan.py` sert les cartes du poly avant celles d'une notion UVSQ (`cartes_poly_d_abord`). Une notion UVSQ sans équivalent au programme reste dans un chapitre « (UVSQ) » numéroté pour passer après le poly (espaces $L^p$ : chapitre 6). **Tri des doublons** (09/12/2026, journal `state/tri_uvsq_mesure.yaml`) : carte par carte, une carte UVSQ qui dit la même chose qu'une carte du poly a le verdict `doublon` : elle sort du plan (`plan.charger_doublons` : ni apprise, ni comptée dans les notions restantes), puis `anki_connect.py transferer [--dry-run]` recopie sa progression sur la carte du poly si celle-ci est encore neuve et la suspend (jamais supprimée : son historique reste sur elle ; l'état d'avant de la carte du poly est noté dans le journal). Verdict `plus` : la carte apporte quelque chose, elle reste, en second. Une notion UVSQ dont toutes les cartes sont des doublons a `couverte_par`. **Anciennes cartes de topologie** (09/12/2026, journal `state/tri_topologie.yaml`, clés `nid:<note>`) : même tri pour les anciennes notes (AoutLicenceMath, été) des sous-paquets `::Cours`, verso manuscrit lu ; un `doublon` est retiré de `couverture.yaml` (il sort ainsi du plan) et `transferer` le traite comme une carte UVSQ ; un `complement` reste rattaché à sa notion.

Règles : une entrée par résultat ou définition nommable. Pas de texte recopié au-delà du nécessaire. Démonstration : une entrée seulement si le cours la présente comme importante ou si la technique est réutilisable. Une page incertaine vaut `page: null`.

## `matieres/<matiere>/couverture.yaml`

**Depuis le 17/11/2026** : les anciennes notes rattachées ici entrent dans la même file que les cartes du système (`plan.cartes_anciennes`, pseudo-cartes `nid:<n>`), dans l'ordre du poly et dans le même plafond `cartes_par_jour` : un chapitre est fini, anciennes notes comprises, avant le suivant. Une carte suspendue n'est jamais proposée (`-is:suspended`). Le tri du 17/11/2026 (doublons et hors poly suspendus, hors poly rangés dans `<matière>::Hors poly`, compléments et prérequis rattachés ici) est journalisé dans `state/tri_anciennes.yaml`, pour pouvoir revenir en arrière.

**Depuis le 18/11/2026, seul ECG dit ce que l'utilisateur sait** : une ancienne note hors ECG (AoutLicenceMath, Centrale, cartes faites à la main dans le paquet L3) déjà apprise dans Anki compte comme jamais faite. Elle reste « à apprendre » jusqu'à une révision dans Anki le jour où le plan l'a donnée ou après (`ClientAnki.nids_a_apprendre`, premier jour donné : `plan.premier_don`, d'après `state/anki_anciennes.yaml` et `state/seance.yaml`). La recherche « à apprendre » de `NOW.md` ne filtre donc pas l'état des anciennes notes, et son paquet filtré se fait avec “replanifier” coché. Une note ECG suit Anki (`is:new`). Le poly de Paris Cité est la source du cours : chaque notion du poly a ses cartes du système. Une ancienne carte de cours qui recoupe une carte du poly sans rien ajouter est suspendue (journal : `state/tri_anciennes.yaml`), jamais supprimée ; les anciennes cartes de méthodes restent rattachées. Les anciennes cartes d'exercices (sous-paquets `::Exercices`, exercices UVSQ faits l'été 2026) ne sont rattachées à aucune notion depuis le 18/11/2026 : hors plan, laissées telles quelles dans Anki (journal : `tri_anciennes`). Le même jour, les anciennes cartes de topologie ont été retriées avec les chapitres 4 à 7 : une ancienne carte n'est rattachée qu'à la notion du chapitre où le poly en parle, jamais à une notion antérieure qui « en aurait besoin ». Les notions du poly couvertes seulement par d'anciennes cartes ont leur demande dans `cartes_a_creer.yaml` (raison « règle du 18/11/2026 »). **Règle du 25/11/2026 :** cela vaut aussi pour une notion couverte par une carte ECG. Le 18/11, ces notions-là, réputées sues, n'avaient reçu aucune carte du poly : 47 notions (38 en probabilités, 5 en mesure, 3 en topologie, plus la loi gamma) ont reçu leurs cartes le 25/11. Toute notion du poly de Paris Cité (hors prérequis, hors notion tirée d'un cours UVSQ en attendant le poly) a au moins une carte du système ; l'ancienne carte reste rattachée, en second. `check.py` le vérifie ; `couverte_par: <notion>` dans `notions.yaml` quand une carte d'une notion voisine dit déjà exactement la même chose. Pour un prérequis, une carte Centrale existante est rattachée plutôt que recopiée ; s'il manque quelque chose : le poly Centrale, sinon un poly de L1-L2 en ligne, jamais de mémoire.

Une entrée par notion : ce que le paquet Anki couvre déjà.

```yaml
topo-n-0012: {statut: couverte, notes: [1786484126572]}   # couverte|partielle|absente ; ids de notes Anki
```

Le jugement porte sur le recto (les réponses sont souvent en image) : un recto qui nomme précisément la notion vaut `couverte`. Un score élevé ne suffit pas, un titre voisin ne suffit pas.

## `matieres/<matiere>/cartes_a_creer.yaml`

```yaml
- id: topo-a-001
  origine: cours_l3                # cours_l3|prerequis_l1l2
  notion: topo-n-0012              # historique : les prérequis y gardent null, leur notion est `<préfixe>-p-NNNN` (voir « Notions de prérequis »)
  titre: 'Théorème de Bolzano-Weierstrass'
  raison: 'absente du paquet'      # absente|partielle : préciser ce qui manque ; prérequis : pourquoi il manque
  programme_ecg: false             # true si c'est au programme d'ECG maths approfondies, donc supposé connu
  exercices: [topo-td4-ex02]       # exercices qui en ont besoin, annales prioritaires d'abord
  priorite: 1                      # 1 sert à une annale prioritaire ; 2 sert à un TD ; 3 le reste
  source: {fichier: topologie/cours/chap3-espaces-compacts.pdf, page: 3}   # null pour un prérequis sans source
  confiance: sure                  # sure|a_confirmer : à confirmer par mini-test ou par l'utilisateur
```

## `matieres/<matiere>/cartes.yaml`

Cartes rédigées par le système, exportées vers Anki par paquets ne contenant que les nouvelles cartes.

```yaml
- id: topo-a-012-1                 # <id de cartes_a_creer>-<k> : une notion peut donner plusieurs cartes
  notion: topo-n-0070
  recto: 'Thm 2.12 : théorème de Baire'
  verso: 'Soit \((X,d)\) un espace métrique complet. Toute intersection dénombrable d''ouverts denses de \(X\) est dense dans \(X\).'
  source: 'Poly de topologie Paris Cité, ch. 2, p. 7'
  chapitre: 'Chapitre 2 - Espace complet'   # sert au nom du sous-paquet
  priorite: 1                      # reprise de cartes_a_creer
  tags: [definition]               # type de la notion ; matière et priorité ajoutées à l'export
```

Règles de rédaction (format demandé par l'utilisateur le 07/11/2026, celui de ses propres cartes) :
- **cartes de cours :**
  - recto = type et nom de l'énoncé : `Déf : <nom>`, `Prop. <n°> : <nom>`, `Thm <n°> : <nom>`, `Lemme`, `Cor.`, `Exemple : <nom>` ou `Preuve : <nom>`, avec le numéro et le nom du poly quand il y en a ;
  - recto d'une carte `Preuve :` (règle du 02/12/2026) : il dit aussi ce qui est démontré, car l'utilisateur retient l'énoncé, pas son numéro : `Preuve : Cor. 1.1 (<nom>)<br>Montrer que : <énoncé court, avec ses hypothèses>`. L'énoncé est celui du poly (ou de la carte Déf/Prop/Thm de la même notion), restreint à la partie que la carte démontre, sans reformulation ;
  - verso = l'énoncé du poly recopié fidèlement, avec son cadre et toutes ses hypothèses ;
  - chaque objet est présenté (règle du 22/12/2026) : quand l'énoncé du poly utilise un symbole sans le dire, le verso commence par une ligne `<b>Cadre :</b> …<br>` qui dit ce qu'est chaque objet (ensemble, tribu, mesure, fonction avec départ et arrivée, notation), même s'il est défini sur une autre carte ; l'énoncé recopié suit, inchangé ;
  - si l'énoncé a plusieurs points, une carte par point, chacune recopiée fidèlement avec son cadre ;
  - une carte `Preuve :` (format du 02/12/2026) doit se comprendre seule, sans prof : l'utilisateur la lit aussi pour découvrir une notion. Verso en deux parties :
    - `<b>Idée :</b>` en 3 à 5 lignes, ce qu'il faut retrouver de tête en révision ;
    - `<b>Preuve détaillée :</b>` en étapes numérotées (`1.`, `2.`…, une par ligne), une idée par étape, qui suit la preuve du poly en ajoutant les sous-étapes qu'il saute, sans en inventer une autre ;
    - chaque passage est justifié (pourquoi c'est permis : positivité, borne, continuité d'une somme finie, hypothèse utilisée), les hypothèses sont nommées au moment où elles servent, les formules longues vont en bloc `\[ ... \]`, aucune étape n'est sautée ; longueur libre, tant que chaque ligne sert ;
    - un ajout absent du poly porte la mention « complément (vérifié par Claude) » ;
    - source d'une preuve (règle du 09/12/2026) : le poly ou les notes de CM seulement ; une preuve du CM plus complète que celle du poly sert de base, avec la page du CM dans `source`. Un résultat dont la preuve n'est dans aucun des deux n'a pas de carte `Preuve :` (pas de preuve rédigée par Claude) ;
  - une remarque ou un résultat des notes de CM absent du poly (règle du 09/12/2026) devient une notion à part, `source` = la note de CM et sa page, rangée au sous-chapitre du poly où le CM la place ;
    - gabarit (une ligne `<b>Cadre :</b>` facultative en tête rappelle les hypothèses) : `<b>Idée :</b> …<br><br><b>Preuve détaillée :</b><br>1. … (justification)<br>2. …<br>\[ … \]<br>3. …` ;
- **cartes d'erreurs** (`*-eNNN`, tag `erreur`) et **prérequis** (tag `prerequis-l1l2`) : une question précise au recto, un verso court. Depuis le 08/11/2026, le debrief ne crée plus de carte d'erreur : une confusion va dans `state/comprehension.yaml` et les cartes existantes de la notion repassent ; les cartes d'erreurs déjà créées restent ;
- maths en MathJax : `\( ... \)` en ligne, `\[ ... \]` en bloc ; pas de liste à apprendre en bloc, la découper ;
- un théorème : hypothèses complètes et conclusion ; une carte à part pour un contre-exemple ou un piège utile ;
- rédigée en lisant la source réelle à la page indiquée, jamais de mémoire ; `source` non vide sur chaque carte ;
- une notion `partielle` : seulement ce qui manque au paquet (indiqué dans `raison`).

Paquet Anki : `tg::Maths::L3 Paris Cité::<Matière>::<chapitre>::Cours` (les cartes d'exercices : `::Exercices`), étiquette `prof-maths` sur chaque carte.

### Cartes d'exercices (`tags: [exercice]`)

Une carte par exercice **nouveau** (première tentative), réussi ou pas (règle du 12/11/2026), et pour une reprise ratée sans carte ; créée à la fin de la séance, même sans debrief ou en log rapide (26/12/2026). Une nouvelle carte n'est exportée qu'avec le champ `relue: 'AAAA-MM-JJ'`, écrit par `anki.py --relues` après la relecture de la session de suivi (27/12/2026, skill `debrief`, §7) ; les cartes déjà dans `anki/registre.csv` n'en ont pas besoin. Le recto est l'énoncé, le verso la correction complète : le lendemain, on retrouve par où attaquer. Elle ne remplace pas la reprise sur papier. L'idée clé du verso est comparée à ce que l'utilisateur a dit retenir à l'étape « blocage » de la séance (skill `seance`, §3.3) ; sa formulation peut être reprise si elle est juste, mais la justesse vient toujours du corrigé.

```yaml
- id: ex-topo-td1-ex06             # `ex-` + id de l'exercice ; ne change jamais
  exercice: topo-td1-ex06          # obligatoire, un seul exemplaire par exercice (contrôlé par check.py)
  notion: topo-n-0018              # notion principale de l'exercice (lue par plan.py)
  recto: |-
    <b>Exo topo-td1-ex06 : <titre></b><br> énoncé condensé, avec toutes les hypothèses et tous les symboles<br>
    <b>Méthode ? Étape clé ?</b>
  verso: |-                        # une ligne par `<br>` ; une ligne `<br>` seule = ligne vide
    <b>Idée clé :</b> une ligne<br>
    <br>
    <b>Arguments à écrire absolument :</b><br>
    • premier argument<br>
    • deuxième argument<br>
    <br>
    <b>Correction :</b> (méthode du corrigé officiel)<br>
    <b>Question 1 : ce que la question demande</b><br>
    1a. Une idée, en une ou deux phrases, avec sa raison (Prop. 1.12 : σ-additivité de \(\mu\)). Donc<br>
    \[\begin{aligned}\mu(A)&=\mu(B)+\mu(A\setminus B)\\&\ge\mu(B)\end{aligned}\]<br>
    1b. (⊂) Première inclusion.<br>
    1c. (⊃) Seconde inclusion.<br>
    <b>Question 2 : …</b><br>
    2a. Théorème utilisé, puis ses hypothèses :<br>
    – \(f_n\) mesurables ✓ ;<br>
    – \(f_n\) positives ✓.<br>
    Conclusion : …<br>
    <br>
    <b>Autre méthode :</b> …<br>
    <br>
    <b>Piège :</b> le piège de l'exercice<br>
    <b>Coquilles / points d'attention :</b> ses erreurs d'inattention et les endroits où sa rédaction prend un risque
  source: 'Énoncé : fichier p.N (Ex k). Corrigé officiel : fichier p.N.'   # ou « Pas de corrigé officiel : vérifiée par Claude, à confirmer »
  chapitre: 'Chapitre 1 - Espace métrique'     # exactement le chapitre des cartes de cours ; l'export ajoute `::Exercices`
  priorite: 1
  tags: [exercice]                 # tag et champ `exercice` vont ensemble
```

Règles :
- **Quand :** tout exercice fait pour la première fois, `reussi` compris ; `non_fait` seulement s'il a été travaillé et le corrigé vu. Une reprise ratée : compléter la carte existante (ou la créer).
- **Coquilles / points d'attention :** tiré de la correction rapide de sa rédaction : coquilles, oublis de justification, notations risquées, même quand ce ne sont pas des pièges de l'exercice. « Aucune » si la rédaction était propre.
- **Verso :** l'idée clé en une ligne (courte), puis la correction complète, fidèle au corrigé officiel, puis le piège éventuel. Depuis le 02/12/2026, la correction se lit seule : une étape par ligne (numérotée), chacune justifiée (hypothèse ou résultat utilisé), formules longues en bloc `\[ ... \]`, jamais de chaîne d'égalités sur plusieurs lignes dans un paragraphe ; aucune étape sautée. `Piège` et `Coquilles / points d'attention` ne changent pas. La référence du corrigé (fichier, page) est dans `source`.
- **Lisible comme le corrigé d'un prof (règle du 01/01/2027, demande de l'utilisateur) :**
  - un titre `<b>Question n : …</b>` par question, seul sur sa ligne ; puis une étape par idée (`1a.`, `1b.`, ou `(i)`, `(⇒)`, `(⇐)`, `(⊂)`, `(⊃)`) ; les deux sens d'une équivalence et les deux inclusions sont toujours séparés ;
  - des phrases courtes et complètes, pas de style télégraphique (« \(f\) continue, donc… » plutôt que « \(f\) cont. : … ») ; la dernière phrase donne la conclusion ;
  - dès qu'un calcul a deux signes `=`, `≤` ou `⟺`, il va en bloc `\[ … \]`, aligné avec `\begin{aligned}`, un signe par ligne. Largeur d'un téléphone : environ 330 px, soit une quarantaine de caractères affichés ; si le premier membre est long, le mettre seul sur sa ligne (`&A\\&=…`). Une fonction par cas : `\begin{cases}` ;
  - les énumérations (cas, hypothèses) en tirets `–` ; une ligne vide fait sortir du tiret ou de l'étape.
- **La présentation vient du code** : `tools/mise_en_forme.py` transforme ce texte à l'export (`anki.py` l'appelle pour les cartes qui ont le tag `exercice`, pas pour les cartes de cours) : texte aligné à gauche, encadrés « Idée clé », « Piège » et « Coquilles », titres, retraits, références en petit. Aucun style à écrire dans `cartes.yaml`. Toute carte nouvelle se contrôle rendue, en 900 px et en 390 px, avec `python tools/voir_cartes.py <ids>` : la séance corrige ce qu'il signale, la relecture regarde chaque image.
- **Anciennes cartes** : même écriture dans `anki/anciennes_corrections.yaml` ; `python -I tools/mise_en_forme.py anciennes` donne le HTML prêt à poser, par id de note.
- **Justesse à 100 % :** le verso vient du corrigé officiel (page du PDF ouverte), sinon d'une solution résolue et vérifiée étape par étape, avec la mention « vérifiée par Claude, à confirmer ».
- **Arguments importants en tête (règle du 10/12/2026) :** après l'idée clé, chaque carte d'exercice liste sous « Arguments à écrire absolument » les justifications qui comptent (hypothèses du théorème utilisé, intégrabilité, indépendance…).
- **Le corrigé officiel suivi pas à pas (règle du 07/12/2026) :** la correction reprend **la méthode du corrigé officiel, dans son ordre et avec ses étapes**, sans en changer l'argument. Les étapes qu'il saute sont complétées, chacune marquée *(ajout)*. Une autre méthode (plus simple, plus proche du cours) ne remplace jamais la sienne : elle vient après, sous **Autre méthode :**, en quelques lignes. Un corrigé officiel faux est corrigé à l'endroit précis, avec *(corrigé officiel faux ici : …)*.
- **Chaque étape dit pourquoi elle est valide (règle du 07/12/2026) :** à la fin de l'étape, entre parenthèses, le résultat utilisé, nommé comme sur les cartes de cours, avec son numéro dans le poly quand il en a un (« (Prop. 1.12 : σ-additivité de μ) », « (Déf. de la tribu : stabilité par complémentaire) », « (hypothèse : f mesurable) »). Quand l'étape applique un théorème, ses hypothèses sont listées et chacune est vérifiée (« convergence monotone : f_n mesurables ✓, positives ✓, croissantes ✓ »). Aucun « donc » sans sa raison, aucun « clairement ».
- **Rangement :** sous-paquet `tg::Maths::L3 Paris Cité::<matière>::<chapitre>::Exercices` (le nom du chapitre est celui des cartes de cours). Le tag `exercice` reste sur la carte. `check.py` refuse un chapitre que les cartes de cours n'utilisent pas.
- **Déjà une carte ?** Ne pas en créer une seconde. Si l'erreur du jour est nouvelle, compléter le verso, puis `python -I tools/anki.py --reexporter <id>`. (`state/a_revoir.yaml` ne sert plus depuis le 26/12/2026 : paquets du jour.)
- **Plan :** elles sont dans « Exercices du jour » (module Anki). Seulement celles au programme (`avancement_cours.yaml`, 01/01/2027) ; les anciennes cartes, faites avant le harness, y sont reliées par `state/anciens_exercices.yaml` (`<id de la note>: <id de l'exercice>`). Les 16 au programme ont une correction rédigée, posée dans Anki au-dessus des captures ; son texte est dans `anki/anciennes_corrections.yaml` (mis en forme par `tools/mise_en_forme.py anciennes`, jamais importé tout seul). Programme ou module changé : `anki_connect.py installer-module`, puis relancer Anki. Sans `paquets_du_jour`, `tools/plan.py` donne ces cartes **à part** des cartes de cours, dans la recherche « exercices à revoir » de `NOW.md`, avec leur propre plafond (`exercices_par_jour` de `dispo.yaml`, 10 par défaut), pour un paquet filtré séparé (depuis le 09/11/2026). Elles ne prennent rien au plafond `cartes_par_jour` du cours, et la recherche « tout le sujet du jour » ne les contient pas.

## Modèle de compréhension (`state/comprehension.yaml`)

Ce que le système pense que l'utilisateur comprend, notion par notion, d'après ce qu'il **dit** (explications à voix haute, questions, raisonnements en exercice) : c'est la donnée principale, la réponse seule n'en est qu'une partie. Écrit au debrief, sauf les notions de la reprise de cours, notées au fur et à mesure par `tools/reprise.py noter`, lu par la séance et par `plan.py`. Une entrée n'existe que pour une notion travaillée.

```yaml
notions:
  topo-n-0012:                     # id de notions.yaml (notion du poly ou prérequis `-p-`)
    niveau: fragile                # inconnue|recitee|fragile|tenue|reliee (table ci-dessous)
    vision: 'Ses mots : « compact = on peut toujours extraire une sous-suite qui converge »'   # 1-2 lignes
    liens:                         # liens qu'il fait correctement
      - {vers: topo-n-0010, texte: 'compact ⇒ fermé borné, et il sait pourquoi'}
    liens_manquants:               # liens utiles qu'il ne fait pas
      - {vers: topo-n-0015, texte: 'ne voit pas que la réciproque exige la dimension finie'}
    confusions:
      - {date: 2026-11-08, texte: 'croit fermé borné ⇒ compact dans tout espace métrique', statut: ouverte}   # ouverte|reparee
    preuves:                       # 6 au plus, les plus récentes
      - {date: 2026-11-08, source: cours, extrait: 'a expliqué B-W sans les hypothèses', verdict: partiel}
      # source : cours|exercice|question (question du debrief)|annexe (utilisée ou ratée en passant, voir règles) ; verdict : juste|partiel|faux
      # source exercice : ajouter `exercice: <id>`
    maj: 2026-11-08
style:                             # sa façon de raisonner, ce qui marche pour lui : 6 lignes au plus
  - 'comprend mieux par un contre-exemple que par la preuve'
```

| Niveau | Preuve qu'il faut (ce qu'il a dit ou fait) |
|---|---|
| `inconnue` | il ne sait pas dire ce que c'est ni à quoi ça sert, ou ce qu'il en dit est faux sur le fond |
| `recitee` | il l'énonce juste (hypothèses comprises), mais ne sait pas dire d'où elle vient ni l'utiliser seul sur un cas nouveau |
| `fragile` | il l'explique avec ses mots et s'en sert, mais hésite, oublie une hypothèse, a besoin d'une relance, ou une confusion ouverte la touche ; une bonne réponse sur un raisonnement confus est classée ici |
| `tenue` | « évident, et je sais pourquoi » : il l'explique sans aide, dit d'où elle vient (idée de preuve ou problème qu'elle résout), sait ce qui casse si on retire une hypothèse, et l'applique seul à un cas nouveau ; aucune confusion ouverte |
| `reliee` | `tenue`, et il la relie correctement à au moins une autre notion (en quoi l'une sert ou entraîne l'autre) ; au moins une entrée dans `liens` |

Règles :
- **Un niveau ne monte que sur preuve**, comme un exercice. Une explication juste donnée juste après qu'on la lui a enseignée prouve au plus `fragile` : `tenue` exige une preuve **à froid** (explication donnée avant l'enseignement, exercice `reussi` où il l'a mobilisée seul, question du debrief, séance ultérieure). Une petite erreur ou un lapsus sur un fond juste ne l'empêche pas s'il réexplique bien le point quand on lui demande « pourquoi ça, et pas ça ? » (26/12/2026) : `tenue`, ou `fragile` s'il le préfère, sans confusion ouverte ; son ordre « mets-la en tenue » est suivi (« tranché par l'utilisateur » dans l'extrait).
- **Un niveau descend dès qu'une preuve le contredit** : une confusion révélée met la notion au plus à `fragile`.
- Confusion `reparee` seulement sur preuve à froid qu'il raisonne juste sur ce point ; on la garde (historique), 8 confusions au plus par notion (supprimer d'abord les plus anciennes réparées).
- **Notion annexe** (`source: annexe`, 26/12/2026, `tools/reprise.py annexe`) : utilisée ou ratée en passant dans une réponse sur une autre notion. Elle reste à poser : ni la part du jour, ni le taux de réussite, ni le repos de 2 jours ne la comptent. `juste` ne monte jamais un niveau ; `partiel` ou `faux` remet une notion `tenue` à `fragile`. `reprise.py suite` la rappelle quand vient son tour.
- `vision` : ses mots, pas ceux du poly. `extrait` : une ligne, 160 caractères au plus.
- Les ids de `liens` et `liens_manquants` (`vers`) sont des notions connues, autres que la notion elle-même.

### Règles pour `plan.py` et `check.py`

**Notions requises par les exercices du jour** (11/11/2026, `plan.notions_requises`) : dans la matière du bloc, les notions et prérequis rattachés de tous les sous-chapitres jusqu'au plus avancé des exercices du bloc, plus les notions des exercices et leurs prérequis. Leurs cartes nouvelles passent hors plafond (au plus `REQUISES_MAX` = 25, ligne « dont k en plus du plafond ») : un exercice n'arrive jamais avant les cartes de ce qu'il suppose. Les notions d'un sous-chapitre **sans exercice** de cet intervalle (`notions_sans_exercice`, hors `tenue`/`reliee`) sont listées à la fin de « Cours » : sinon elles n'y passeraient jamais.

**Notions posées ensemble** (`avec: <id>` dans `notions.yaml`, 26/12/2026) : la démo, l'exemple, le cas particulier ou la définition qui ne fait qu'une question avec sa notion (« la topologie d'une distance est séparée » avec « topologie associée à une distance »). La reprise du cours (`plan.groupes_notions`) pose le groupe en une question, jumelles `meme_que` comprises ; il n'est tenu que si **chaque** membre l'est (même exigence qu'avant). `reprise.py suite` liste les membres sous « même question » ; `reprise.py noter <tête> … --couvre <ids>` note ceux qu'il a vraiment montrés et dit ceux qui manquent. `avec` désigne une tête (jamais une notion qui a elle-même un `avec`), dans la même matière. Une notion fragile ne revient pas avant 2 jours (`REPOS_FRAGILE`), sauf cours raté en exercice.

**Notions jumelles** (`meme_que: [ids]` dans `notions.yaml`, depuis le 11/11/2026) : la même notion dans deux matières (limsup d'ensembles en mesure et limsup d'événements en proba, Hölder, Fubini…). Lien dans les deux sens (`check.py`). Le plan (`plan._comp`) donne à chaque notion l'entrée la plus récente (`maj`) entre la sienne et celles de ses jumelles, marquée `via: <id>` si elle vient d'une jumelle : une notion travaillée en mesure n'arrive donc pas comme jamais vue en proba. Le debrief écrit l'entrée de la notion travaillée (celle du plan). Un lien `meme_que` seulement si les énoncés disent la même chose (μ ou P près) ; une notion qui en regroupe deux peut avoir deux jumelles.

Ensembles : **à consolider** = niveau `inconnue`, `recitee` ou `fragile`, ou au moins une confusion `ouverte` ; **faible** = niveau `recitee` ou `fragile`, ou une confusion `ouverte`. Une notion absente de `comprehension.yaml` n'est ni l'un ni l'autre. Sous-chapitre d'une notion : `f"{chapitre} > {sous_chapitre}"` ; d'un exercice : son `sous_chapitre` ; comparaison par `etat.cle_sc`.

**(a) NOW.md, section « À consolider »** (juste avant « Cours », comptée dans les 60 lignes ; omise si vide ou sans matière du bloc). Notions *à consolider* de la matière du bloc dont le sous-chapitre est dans `sc_precedents(ctx, plan) + [plan["sous_chapitre"]]`, plus les prérequis `inconnue` rattachés (règle d) à ces sous-chapitres, quelle que soit leur matière. Ordre : confusion ouverte d'abord, puis niveau (`inconnue`, `recitee`, `fragile`), puis sous-chapitre, puis id. Au plus **5** lignes ; au-delà, une ligne « + k autres ». Une ligne : `` - `<id>` <titre court> · <niveau> · <vision, sinon dernière confusion ouverte> · <fichier> p.<page> ``, ramenée à 160 caractères (`_court`). Pour la séance, la confusion ouverte la plus récente prime sur la vision.

**(b) Cartes** (sans `paquets_du_jour` seulement ; depuis le 26/12/2026, la notion est reposée en cours et ses cartes suivent Anki)**.** 1) Les cartes déjà apprises des notions *faibles* reviennent dans « à réviser », comme `a_revoir` (recherche Anki : `"Id:<id>"` des cartes de `cartes.yaml` de `notion:` = la notion, et `nid:` de ses notes dans `couverture.yaml`), **à la première séance après `maj`** : séance du jour `d` telle que `maj < d` et aucun jour travaillé `f` avec `maj < f < d` (même consommation que `a_revoir_dus`, avec `pour` = lendemain de `maj`). Une seule recherche, fusionnée avec celle de `a_revoir`, sans doublon. 2) Dans `ordre_cartes`, les cartes nouvelles (`libres`) d'un prérequis `inconnue` passent juste après les cartes à tags prioritaires (`erreur` ; les cartes `exercice` ont leur propre liste), avant les `a_revoir` dues, quelle que soit la matière du bloc ; le plafond `cartes_par_jour` est inchangé.

**(c) Exercices.** Un exercice est *prioritaire* si l'une de ses `notions` est *faible*. Reprises : clé de tri `(etat != "a_revoir", non prioritaire, du, ordre)`, plafond `minutes_reprises_max` inchangé. Bloc (`candidats_bloc`) : à l'intérieur de chaque sous-chapitre seulement, clé `(non prioritaire, catégorie, ordre)` ; l'ordre des sous-chapitres et la butée de `plan_jour` ne changent pas. L'étape annale (b) de `plan_jour` est inchangée : une annale n'est jamais retirée ni déplacée par cette règle.

**(d) Prérequis multi-matières.** `requis_par` contient des ids d'exercices ou de notions, de n'importe quelle matière. Rattachements d'un prérequis P : son propre sous-chapitre, et, pour chaque matière où figure un élément de `requis_par`, le **premier** sous-chapitre (min `cle_sc`) qui contient l'un de ces éléments. Partout où le code sert les prérequis d'un sous-chapitre (`notions_sc`, `ordre_cartes`, `anciennes_notes`), il sert P à chacun de ses rattachements, avant les notions du poly ; les doublons de cartes restent éliminés. `notions_des_exercices` ajoute aussi P quand une notion de son `requis_par` figure au cours du jour ou parmi les notions des exercices du jour.

**(e) `check.py`** refuse : un fichier dont la racine n'a pas exactement `notions` (dict) et `style` (liste de 6 chaînes au plus) ; un id de notion inconnu (clé ou `vers`), ou `vers` égal à la clé ; un `niveau` hors des cinq ; un `statut` hors `ouverte|reparee` ; une `source` hors `cours|exercice|question|annexe`, un `verdict` hors `juste|partiel|faux` ; un `exercice` inconnu ; une date (`maj`, confusions, preuves) qui n'est pas AAAA-MM-JJ valide ou qui est postérieure à aujourd'hui ; plus de 6 preuves ou 8 confusions ; un `extrait` de plus de 160 caractères ; `tenue` ou `reliee` avec une confusion ouverte ; `reliee` sans `liens`. Le fichier absent ou `notions: {}` est valide.

## Points de méthode (`state/points.yaml`, 25/12/2026)
Ce qu'il a raté en exercice, qui est réutilisable et qui n'est pas dans le poly. Une incompréhension du cours va dans `confusions` de `comprehension.yaml`, pas ici. Écrit seulement par `tools/reprise.py`.

```yaml
- id: pt-001
  exercice: pro-td2-ex04
  matiere: proba
  question: Q2                 # facultatif
  point: "…"                   # ce qu'il faut savoir faire, 160 caractères au plus
  cree: '2026-12-25'
  statut: ouvert               # ouvert | acquis
  essais: [{date: '2026-12-26', verdict: juste, extrait: "ce qu'il a dit"}]      # juste | partiel | faux
```
- `acquis` : réponse `juste` sans aide, un autre jour que la création du point et que tout essai précédent. Un essai raté ensuite le rouvre.
- `plan.points_sans_fin` (`reprise.py points --suite`) : s'il veut continuer, sans limite, jusqu'à ce qu'il dise stop ; ouverts pas vus du jour, puis notés du jour, puis ratés du jour sur un autre cas, puis acquis à rafraîchir.
- `plan.points_du_jour` : 3 par jour d'office, encore ouverts, pas vus le jour même, matière pas encore examinée, le plus ancien d'abord. `NOW.md` les donne sous « Après le cours ».

## Résultat d'un exercice (`state/resultats.yaml`)
`reussi` (seul), `aide` (réussi avec un indice), `presque` (pas loin avec l'aide), `non_fait` (ouvert, mais bloqué dès le début). Un exercice pas commencé n'a pas de ligne : il revient seul au prochain plan (ligne saisie à tort : `resultat.py retirer <id> --date D`, sinon le plan le croit vu). Correspondance avec les tableurs : Réussi → `reussi`, Pas loin → `presque`, Loin et Non fait → `non_fait`.

```yaml
- date: 2026-11-09
  exercice: topo-td1-ex09
  resultat: presque            # jugement d'ensemble ; `reussi` si et seulement si toutes les questions le sont
  palier_aide: 1
  note: 'Q2 : ...'
  questions: {Q1: reussi, Q2: presque, Q3: reussi}     # facultatif (depuis le 09/11/2026)
  points: {Q2: 'cas k=0 oublié'}                        # ce qui a bloqué, par question non réussie (10/11/2026)
  complet: true                                         # la liste couvre tout l'exercice
```

**Suivi par sous-question** (`resultat.py ajouter <id> --questions "Q1=reussi,Q2=presque"`) :
- Chaque question a son niveau, avec les règles d'un exercice. Une tentative sans `questions` porte sur l'exercice entier : toutes les questions connues prennent son résultat.
- Une reprise partielle ne cite que les questions refaites ; les autres gardent leur niveau. `Q1-directe`, `Q1-reciproque` découpent `Q1`, qui disparaît.
- **Niveau effectif de l'exercice** (`etat.historique`) : le résultat déclaré ; un `reussi` alors qu'une question connue ne l'est pas devient le moins bon des questions restantes. L'exercice n'est donc `acquis` que quand chaque question a été réussie seule.
- **Points de blocage** (`--point "Q2=texte"`, `etat.points`) : un texte court par question non réussie, accroc léger compris. `NOW.md` l'écrit à la reprise : « **seulement Q2 (cas k=0 oublié)** (Q1 déjà juste) », ou « **à refaire : Q1 (…)** » si rien n'est encore juste. Le point d'une question disparaît quand elle est réussie.
- Le 10/11/2026, le détail des 14 exercices déjà tentés à plusieurs questions a été enregistré d'après les notes des debriefs (dernière ligne de chaque exercice, `complet: true`). La reprise d'entretien (acquis, maîtrisé) porte sur l'exercice entier.
- **Reprise d'un exercice à revoir** (`plan.reprise_partielle`) : seulement les questions non `reussi`, au prorata de `temps_min` (10 min au moins). `NOW.md` l'écrit « **seulement Q2** (Q1, Q3 déjà justes) ». La marge à l'échéance compte toujours l'exercice entier, qui reviendra en entretien.
- **Reste non détaillé** : si l'exercice n'avait qu'un résultat global, la première tentative détaillée ajoute la pseudo-question `reste` à cet ancien niveau (`etat.maj_questions`). Une reprise « Q3=reussi » ne rend donc pas l'exercice acquis. `complet: true` (`--complet`) dit que la liste couvre tout l'exercice et retire ce reste.
- La première tentative détaillée liste toutes les questions. `check.py` refuse un `resultat` différent du moins bon de `questions`, une question au résultat invalide, `reussi` avec un palier d'aide, `aide` au palier 0, deux résultats du même exercice le même jour, et une carte d'exercice sans corrigé officiel dont la source ne dit pas « Pas de corrigé officiel ».

## Calendrier de fin de semestre (`state/dispo.yaml`, règles du 15/12/2026)
- Exception `quota` avec **`plafond: true`** (23/12/2026) : temps fixé par l'utilisateur ; `raison` (facultatif, « jour allégé » par défaut) s'affiche en tête de `NOW.md` ; ses `minutes_exercices_jour` ne sont jamais relevées par le calibrage, le reste se répartit sur les jours suivants.
- Exception **`veille`** : `{type: veille, date: 2027-01-06, matieres: [topologie]}` (`matieres` absent : toutes). Une date, pas une période (pas de `du`/`au`). Aucun exercice nouveau pour ces matières ce jour-là ; si toutes les matières encore actives y sont, `minutes_exercices` et `minutes_cours` du jour valent 0 (`etat.jour_info` : `veille_jour: true`, le jour n'est pas `off`), sinon `info["veille"]` liste les matières. `check.py` refuse une date invalide ou une matière inconnue.
- **Jour d'examen** (17 et 22/12/2026) : chaque date de `examens_par_matiere` reçoit `minutes_jour_examen` (entier, minutes, cours compris ; absent ou 0 : cartes dues seulement). `etat.jour_info` donne `examen_jour: [matières]`, jamais `off`, même hors période, et : `fixe: true` avec `minutes_exercices` et `minutes_cours` si d'autres matières restent sans examen le lendemain ; sinon 0 minute d'exercices, `veille_jour: true` et, s'il y a une `veille` ce jour-là, `minutes_revision` et `veille: [matières]`.
- **`examens_blancs_dates: true`** : active les examens blancs datés (J-4 à J-2 de l'examen de la matière, `examens_par_matiere` puis `examens`). `examen_blanc_des: {matiere: date}` (02/01/2027) : le blanc de cette matière n'est pas proposé avant cette date, choisie par l'utilisateur. Une annale peut porter `annale.duree_min` (minutes) pour fixer la durée chronométrée du blanc ; sinon topologie 2 h, modélisation et proba 1 h 30, mesure 3 h. Le blanc ne prend que des annales de Paris Cité (une source `etab: paris-cite`). `limite_examen_blanc: {matiere: sous-chapitre}` (16/12/2026) borne le blanc d'une matière quand sa limite de cours va plus loin que le programme de son examen (proba : ch. 1 à 3).
- **`seulement_vitaux_des`** (16/12/2026) : `{matiere: sous-chapitre}`, par exemple `{proba: "Chapitre 4 - Vecteurs aléatoires > 4.1.1 Définition"}`. À partir de ce sous-chapitre, seuls les exercices `importance: vital` sont dans le périmètre (objectif, charge, annales, bloc).
- **`cartes_apres_fin`** (16/12/2026) : liste de `{matiere, des, debut, fin[, cartes_par_jour]}` (`des` : « chapitre > sous-chapitre » d'une notion ; `debut`, `fin` : dates). Les notions de la matière à partir de `des` sortent du quota de `fin_cartes`, même au-delà de la limite de cours, et sont réparties de `debut` à `fin`. Avec `cartes_par_jour` (22/12/2026), le rythme est fixe : chaque jour, des notions entières dans l'ordre du poly, au plus près de ce nombre de cartes (au moins une notion), sans rattrapage et sans rien après `fin`. `check.py` refuse une matière ou un sous-chapitre inconnu et une période inversée.
- **`tous_les_td: true`** (23/12/2026) : un exercice de TD de Paris Cité dans la limite de cours, secondaire ou exotique, compte comme `important` au chargement (`plan.td_au_programme`) ; le fichier garde sa valeur (`importance_fiche` en mémoire).
- **`en_dernier: [ids]`** (01/01/2027) : exercices au programme que `tous_les_td` ne relève pas (hors objectif et charge) ; ils passent quand tout le reste est vu, dans l'ordre de la liste, avant le bonus hors programme. Jamais une annale (`check.py`).
- **`paquets_du_jour: true`** (26/12/2026) : le module Anki (`anki/module_vertes`) prépare les paquets ; la section Anki de `NOW.md` (`plan.lignes_anki`) ne contient plus aucune recherche, sauf pour des cartes de cours jamais vues. Absent ou `false` : anciennes sections (« d'abord », « à apprendre ensuite », « exercices à revoir », « à réviser »).
- **`journee: {des, anki, cours, exercices, reprises}`** (26/12/2026) : la journée type de l'utilisateur, en minutes, affichée à partir de `des` (`plan.journee_type`) dans `NOW.md` et par `reprise.py bord`. Affichage seulement : le temps d'exercices réel vient de l'exception `quota` de la même période.
- **`fin_programme`** (23/12/2026) : dates croissantes, ou liste vide (depuis le 26/12/2026 : chaque matière suit alors `fin_par_matiere`, la veille de son examen). La première pas encore passée est l'échéance commune de tout le programme (hors examens blancs, qui gardent J-4 à J-2) : le temps par jour et le rythme se calibrent dessus.
- **`bonus_vitaux: true`** (23/12/2026) : quand plus rien du programme n'attend, les exercices `vital` au-delà de la limite de cours (annales comprises) remplissent la séance, section « Bonus » ; hors objectif et charge, jamais pour une matière déjà examinée. Les cartes de `cartes_apres_fin` attendent aussi ce moment, même après leur `debut`.
- **`reprise_cours: {debut, apres, par_examen}`** (23/12/2026 ; `par_examen: true` depuis le 26/12/2026 : l'échéance du cours est l'examen de chaque matière, plus `fin_programme` ; fini l'avant-veille, la veille rattrape ce qui n'est pas tenu ; `plan.parts_du_jour` donne le nombre du jour et la part de chaque matière, l'examen le plus proche d'abord) : section « Reprise du cours au programme » de `NOW.md`, à la place du cours de 30 min (`plan.reprise_cours`). Notions du programme pas encore `tenue` ou `reliee` sur une preuve datée de `debut` ou après, réparties jusqu'à cette échéance (sans `par_examen` : jusqu'à `fin_programme`, puis `apres` notions par jour). Nombre du jour = ce qui reste / taux de réussite récent / jours (`plan.taux_tenue`, 26/12/2026), jamais vues et pas encore tenues au prorata de ce qui reste ; `tools/reprise.py suite` donne la suite sans fin. Veille d'examen : la matière examinée seulement.
- **`exercices_en_plus`** (16/12/2026) : liste de `{matiere, des, ids}` : exercices au-delà de la limite de cours gardés quand même dans l'objectif et la charge ; planifiés à partir de `des`, répartis jusqu'à la veille de l'examen (section « Application hors limite de cours » de `NOW.md`). `check.py` refuse un id inconnu, d'une autre matière, ou une annale.

## Exercices d'intuition (`state/intuition.yaml`)
Écrit par la session qui choisit ces exercices, jamais modifié par `plan.py` : `{matiere: [{id, raison}]}`, par exemple `mesure: [{id: mes-td3-ex07, raison: "…"}]`. `id` : un exercice planifiable de cette matière ; `raison` : une phrase (affichée dans `NOW.md`). Fichier absent ou vide : valide, sans effet. `check.py` refuse une matière inconnue, un exercice inconnu, d'une autre matière ou non planifiable, un doublon, une raison vide.

## Corrigés
Un corrigé officiel peut contenir une erreur (constaté sur le corrigé de `mes-td1-ex05`, où lim sup et lim inf sont inversées) : en cas de désaccord au debrief, on vérifie plutôt que de trancher par autorité.

Priorité au corrigé officiel. Sans corrigé officiel, un corrigé n'est écrit qu'à la demande, puis vérifié (voir `docs/PLAN.md`, étape 8). Son statut reste visible.

**Corrigés rédigés par Claude (23/12/2026, demande de l'utilisateur, topologie d'abord)** : `matieres/<matiere>/corriges.md`, une section `## <id>` par exercice (idée clé, solution avec la raison de chaque étape, piège), versionné avec son PDF pour servir sur les deux PC. `python tools/corriges.py <matiere>` refait `corriges.pdf` (un exercice par page) et écrit `corrige: {statut: verifie, ref}` ; il refuse de remplacer un corrigé officiel. Jamais présenté comme officiel : les cartes gardent « Pas de corrigé officiel : solution vérifiée par Claude, à confirmer » (`check.py`).
