# À reprendre : séance du 11/12 non finie

> **Mis à jour le 12/12 : debrief fait sur le premier PC (voir `journal/2026-12-11.md`). Ne pas refaire la séance sur l autre PC ; seul le résultat de `mes-tdrev-ex02` reste à enregistrer.**

Séance commencée le 11/12 à 10 h 26, interrompue : l'utilisateur la reprend sur son autre PC. Rien n'est enregistré dans state/resultats.yaml pour ces exercices. Pas de debrief, pas de `journal/2026-12-11.md`.

## Le plan du jour

Matière : **mesure**, Chapitre 1 - Tribus, espaces mesurables et applications mesurables > 1.1 Notion de tribu. 11 exercices (205 min) et 30 min de cours. Aucune reprise avec Claude.

Cours (30 min) :
1. `mesure-n-0008` Tribu (σ-algèbre), espace mesurable (fragile), poly p. 5
2. `mesure-n-0011` Tribu engendrée (fragile), poly p. 5
3. `mesure-n-0026` Mesure positive (fragile), poly p. 7
4. `mesure-n-0042` Partie µ-négligeable (fragile, via `proba-n-0006`), CM du 20/10 p. 2

Exercices, dans l'ordre (détail et corrigés dans la copie du NOW.md plus bas) :
1. [ ] `mes-tdrev-ex02` (10 min)
2. [ ] `mes-tdrev-ex06` (10 min)
3. [ ] `mes-tdrev-ex07` (10 min)
4. [ ] `mes-tdrev-ex03` (10 min)
5. [ ] `mes-cc1-2324-ex03` (20 min)
6. [ ] `mes-ex-2324-ex02q1` (25 min)
7. [ ] `mes-cc2l3-2425-ex04` (35 min)
8. [ ] `mes-ex-2425-ex02q1` (20 min)
9. [ ] `mes-td5-ex09` (20 min)
10. [ ] `mes-td5-ex03` (25 min)
11. [ ] `mes-cc2-2324-ex01q1` (20 min)

## Où il en est

- **Fait** : le plan est calculé, commité et poussé (2f24685), et la séance a été présentée (section « Échéance » comprise).
- **Anki** (lecture sur le premier PC au moment de l'arrêt) : 284 cartes revues dans la journée, toutes recherches confondues, dont 9 des cartes « déjà données » liées aux exercices. **Restent** : les 70 nouvelles du cours des exercices (aucune revue), les 10 nouvelles d'exercices à revoir (aucune), puis les 2 nouvelles et 2 anciennes « à apprendre ensuite » (aucune). Ce relevé ne voit pas des révisions faites ailleurs et pas encore synchronisées.
- **Cours** : pas commencé. Première question posée sur `mesure-n-0008`, sans réponse : « avec tes mots, qu'est-ce qu'une tribu sur un ensemble X, et pourquoi ne prend-on pas simplement toutes les parties de X ? »
- **Exercices** : l'utilisateur a travaillé les ex. 1 à 6 et commencé l'ex. 7, d'après ses verdicts ci-dessous (section « Ce qu'il a dit »). Les cases ci-dessus restent décochées tant que rien n'est enregistré.

## Ce qu'il a dit en vue du debrief

Verdicts donnés par l'utilisateur dans une conversation annexe (« Correction exercice 1 »), relayés par message. **Rien n'est enregistré** ; ce sont des déclarations à confirmer avec lui au debrief.

- **Ex 1** `mes-tdrev-ex02` (union de deux tribus) : il conclut « faux », ce qui est correct. A lu le corrigé donné dans la conversation annexe. À lui demander : avait-il trouvé seul son contre-exemple ? Sinon `aide`.
- **Ex 2** `mes-tdrev-ex06` (continue ⇒ mesurable) : réussi, tranché par lui. Il avait supposé seul la tribu borélienne, que l'énoncé ne précise pas.
- **Ex 3** `mes-tdrev-ex07` (indicatrice) : réussi, deux sens traités. Sens direct par la contraposée avec le singleton {1}, tranché par lui.
- **Ex 4** `mes-tdrev-ex03` (tribu trace) : presque, tranché par lui. Il a demandé comment montrer la stabilité de la tribu trace. À lui demander : la raison exacte du « presque » (pour la carte).
- **Ex 5** `mes-cc1-2324-ex03` (Markov) : réussi. Il a demandé s'il fallait redémontrer Markov (oui, c'est l'énoncé).
- **Ex 6** `mes-ex-2324-ex02q1` (\(f(e^{-x/n})\), Beppo-Levi) : réussi, tranché par lui. Il croyait d'abord que ce n'était ni la convergence dominée ni Beppo-Levi ; indices de palier 1 à 3 (monotonie en \(n\), cas \(f(1)>0\) / \(f(1)=0\)), puis correction complète lue. À lui demander : quelle limite avait-il trouvée avant ? Selon la réponse, `aide` possible. **Le corrigé officiel** (examen-2023-2024-corrige, p. 1) écrit \(f(0)\) au lieu de \(f(1)\) pour la limite simple : à noter sur la carte.
- **Ex 7** `mes-cc2l3-2425-ex04` : en cours. Q1 faite « sans faire exprès » avec Beppo-Levi envisagé ; indices de palier 1 et 2 sur Q1, puis correction complète de Q1 et Q2 lue (donc `aide` sur Q1 et Q2 s'il le compte ainsi). Il a utilisé Markov pour Q2 avec \(0<a<1\). Q3 pas faite.
- **Ex 8** `mes-ex-2425-ex02q1` (convergence dominée pour \(f_n e^{-f_n}\)) : verdict de l'utilisateur « presque ». Il a dit lui-même « j'ai tout faux » sur sa rédaction avant de lire le corrigé, puis a compris. L'autre conversation lit l'erreur comme portant sur l'étape clé (la domination), donc plutôt une vraie faute qu'une coquille. **À trancher au debrief** : `presque` tient-il, ou `aide` (jugement de Claude, car l'étape clé a été manquée avant le corrigé) ? À regarder sur sa rédaction, si elle existe. Erreurs à noter dans `comprehension.yaml` et sur la carte (point d'attention) :
  1. Pour dominer, il voulait borner les \(f_n\) par « mesurable, donc finie presque partout, donc bornée » : deux implications fausses (une fonction réelle est finie partout par définition ; finie n'implique pas bornée, cf. \(1/x\) sur \(]0,1]\)). La bonne idée : \(\varphi(t)=te^{-t}\) est bornée par \(1/e\) sur \(\mathbb R^+\), donc \(f_ne^{-f_n}\le 1/e\) pour tout \(n\).
  2. Il a cru que des \(f_n\) continues sur \([0,1]\) donnaient la domination (chacune est bornée). Faux : il faut une borne uniforme en \(n\) (contre-exemple \(f_n=n\)). Compris en cours d'échange.
  3. Il a cité « \(f\) intégrable donc finie presque partout » en oubliant l'hypothèse d'intégrabilité (il ne parlait que de mesurabilité). Corrigé.
  4. Acquis : il reconnaît que c'est un exercice de convergence dominée et a compris la domination par \(1/e\). La positivité des \(f_n\) est nécessaire (\(te^{-t}\) non bornée sur \(\mathbb R^-\)), ainsi que le domaine de mesure finie.
  Notions concernées : convergence dominée, fonction mesurable / intégrable / finie presque partout (partie \(\mu\)-négligeable).
- **Ex 9 à 11** : pas commencés à la connaissance de cette conversation annexe.
- Remarque de plan : le titre de `mes-cc2-2324-ex01q1` dans `NOW.md` dit \((1+x^n)^n\), l'énoncé du PDF est \((1+\frac xn)^n\) (vérifié sur le PDF). Corriger le titre à la source.

## Au debrief

1. Skill `debrief`, dans la même conversation que la reprise.
2. Enregistrer seulement les exercices qu'il dit avoir faits (`resultat.py ajouter ... --date` = le jour où l'exercice est fait). Il tranche entre `reussi` et `presque`. Ceux qui ne sont pas faits reviennent seuls dans un plan suivant.
3. Une carte d'exercice par exercice nouveau fait, compréhension (`state/comprehension.yaml`) pour les notions travaillées.
4. `python tools/plan.py bilan --date 2026-12-11`, recopié dans `journal/2026-12-11.md`, puis `tools/check.py` et commit à chemins explicites.
5. À signaler, sans urgence : NOW.md dit examens « semaine du 2027-01-04 », CLAUDE.md dit semaine du 11/01. Date à confirmer.

## Sur l'autre PC

1. Synchroniser Anki (bouton Sync) puis le laisser ouvert.
2. `git pull`
3. Ouvrir une **nouvelle** conversation Claude dans `D:\Projets\prof-maths` et dire : « je reprends la séance du 11/12, lis journal/REPRENDRE_seance_2026-12-11.md ».
4. **Ne pas recalculer le plan** : ne pas relancer `plan.py seance`, `NOW.md` est commité.
5. Faire Anki, le cours, puis les exercices non cochés ci-dessus, et le debrief.

---

Copie du NOW.md du 11/12 (commit 2f24685) :

# NOW — séance ven. 2026-12-11 10:26 (normal)

Bloc du jour : Mesure — Chapitre 1 - Tribus, espaces mesurables et applications mesurables > 1.1 Notion de tribu (vitaux vus 2/2)
Dernier jour travaillé : 2026-12-10 (jeu.)

## Exercices (205/205 min)
### Bloc (205 min)
- [ ] `mes-tdrev-ex02` Union de deux tribus · 10 min · mesure/td/td-revisions-corrige.pdf p.1 (Assertion 2)
- [ ] `mes-tdrev-ex06` Une fonction continue est mesurable · 10 min · mesure/td/td-revisions-corrige.pdf p.2 (Assertion 6)
- [ ] `mes-tdrev-ex07` Indicatrice mesurable si et seulement si A mesurable · 10 min · mesure/td/td-revisions-corrige.pdf p.2 (Assertion 7)
- [ ] `mes-tdrev-ex03` Tribu trace sur B · 10 min · mesure/td/td-revisions-corrige.pdf p.1 (Assertion 3)
- [ ] `mes-cc1-2324-ex03` Inégalité de Markov et ensemble {f=+inf} · 20 min · uvsq/mesure/Théorie de la mesure/Annales/CC1-2023-2024.pdf p.1 (Ex 3)
- [ ] `mes-ex-2324-ex02q1` Limite de ∫ f(e^{-x/n}) avec f croissante · 25 min · uvsq/mesure/Théorie de la mesure/Annales/examen-2023-2024.pdf p.1 (Ex 2 q1)
- [ ] `mes-cc2l3-2425-ex04` Queue d'une fonction intégrable et limsup/liminf de {|f|>=n} · 35 min · uvsq/mesure/Théorie de la mesure/Annales/CC2-L3Math-2024-énoncé-et-correction.pdf p.1 (Ex 4)
- [ ] `mes-ex-2425-ex02q1` Convergence dominée pour f_n e^{-f_n} · 20 min · uvsq/mesure/Théorie de la mesure/Annales/examen-2024-2025.pdf p.1 (Ex 2 q1)
- [ ] `mes-td5-ex09` Limite avec 1/(1+n sin^2 x) · 20 min · mesure/td/td5.pdf p.2 (Ex 9)
- [ ] `mes-td5-ex03` Contre-exemple n 1_]0,1/n] · 25 min · mesure/td/td5.pdf p.1 (Ex 3)
- [ ] `mes-cc2-2324-ex01q1` Limite de ∫ x^{1/n}/(1+x^n)^n · 20 min · uvsq/mesure/Théorie de la mesure/Annales/CC2-2023-2024.pdf p.1 (Ex 1 q1)
Paquet filtré « Exercices seul » (55 cartes d'exercices réussis ou presque ; “replanifier” **coché** : Anki décide quand les revoir) :
```
("Id:ex-topo-td1-ex04" or "Id:ex-topo-td1-ex06" or "Id:ex-topo-td1-ex05" or "Id:ex-topo-td1-ex08" or "Id:ex-topo-td1-ex09" or "Id:ex-topo-uvsq-td1-ex03q1" or "Id:ex-topo-td1-ex07" or "Id:ex-topo-td1-ex14" or "Id:ex-topo-dm2020-21-ex01" or "Id:ex-topo-uvsq-td1-ex09q2" or "Id:ex-topo-uvsq-cc1-2025-ex02q1" or "Id:ex-topo-uvsq-cc1-2024-ex03q2" or "Id:ex-topo-uvsq-cc1-2025-ex03q1" or "Id:ex-topo-td2-ex02" or "Id:ex-topo-td2-ex11" or "Id:ex-mes-td2-ex01" or "Id:ex-mes-td3-ex04" or "Id:ex-mes-cc1-2425-ex03" or "Id:ex-mes-td1-ex06" or "Id:ex-mes-cc1-2324-ex01" or "Id:ex-mes-td2-ex08" or "Id:ex-mes-td3-ex01" or "Id:ex-mes-ex-2526-ex01" or "Id:ex-mes-ex-2425-ex01" or "Id:ex-mes-td4-ex04" or "Id:ex-mod-td1-ex01" or "Id:ex-mod-td1-ex02" or "Id:ex-mod-td1-ex08" or "Id:ex-mod-td2-ex01" or "Id:ex-mod-td2-ex02" or "Id:ex-mod-td2-ex04" or "Id:ex-mod-td2-ex06" or "Id:ex-mod-td2-ex05" or "Id:ex-pro-par2425-ex01" or "Id:ex-pro-td1-ex05" or "Id:ex-pro-td1-ex07" or "Id:ex-pro-uvsq-chap-1-exam-24-25-ex1" or "Id:ex-pro-td2-ex02" or "Id:ex-pro-td2-ex03" or "Id:ex-pro-td2-ex06" or "Id:ex-pro-td1-ex08" or "Id:ex-pro-td2-ex07" or "Id:ex-pro-exa2425-ex01" or "Id:ex-pro-uvsq-chap-3-ex-7" or "Id:ex-pro-uvsq-chap-3-ex-8" or "Id:ex-pro-uvsq-chap-3-exam-24-25-ex2" or "Id:ex-pro-uvsq-chap-3-exam-23-24-ex3" or "Id:ex-pro-uvsq-chap-4-ex-2" or "Id:ex-pro-td4-ex01" or "Id:ex-pro-td4-ex07" or "Id:ex-pro-uvsq-chap-3-ccr-2024-ex2" or "Id:ex-pro-uvsq-chap-4-ex-11" or "Id:ex-pro-uvsq-chap-6-ex-3" or "Id:ex-pro-uvsq-chap-6-ex-4" or "Id:ex-pro-uvsq-chap-6-exam-24-25-ex6") (is:due or is:new)
```

## À consolider
- `mesure-n-0001` Ensemble dénombrable · fragile (via `topo-p-0003`) · exposant p de Z dans 2^p : propose |p| (g(1,2)=g(-1,2), perd le signe) avant de reprendr…
- `mesure-n-0002` Image réciproque et ses propriétés · fragile · mes-td4-ex05 Q5 : bloque sur l'existence de la mesure, ne voit pas que la surjectivité rend μ(…
- `mesure-n-0003` Indicatrice d'une partie · fragile · Q4 ex06 : ne voit pas limsup 1_{A_n} = 1_{limsup A_n} seul ; part sur epsilon-N alors qu'une suite decro…
- `mesure-n-0047` Dénombrabilité usuelle · fragile (via `topo-p-0003`) · exposant p de Z dans 2^p : propose |p| (g(1,2)=g(-1,2), perd le signe) avant de repren…
- `mesure-n-0008` Tribu (σ-algèbre), espace mesurable · fragile · écrit « ∅ inclus dans T », « A ⊂ 𝒜 », « f^{-1}(B) ⊂ ℰ » pour ∈ (corrigé plusieurs fois, y com…
- + 2 autres

## Cours (30 min)
- `mesure-n-0008` Tribu (σ-algèbre), espace mesurable · déjà vu : fragile · mesure/cours/poly-mesure-integration.pdf p.5
- `mesure-n-0011` Tribu engendrée · déjà vu : fragile · mesure/cours/poly-mesure-integration.pdf p.5
- `mesure-n-0026` Mesure positive · déjà vu : fragile · mesure/cours/poly-mesure-integration.pdf p.7
- `mesure-n-0042` Partie $\mu$-négligeable · déjà vu : fragile (via `proba-n-0006`) · mesure/notes/cm-2026-10-20.pdf p.2
- Avant les exercices qui suivent, à voir aussi (sous-chapitre sans exercice) : `mesure-n-0085` Compact de Cantor ; `mesure-n-0086` Intégrale d'une fonction étagée po… ; `mesure-n-0087` Propriétés de l'intégrale des fonc… ; `mesure-n-0088` Intégrale sur une partie mesurable ; + 15

## Anki — tout le sujet du jour
```
(nid:1765287268013,1768230269315,1768230281515,1768230315204,1768230336717,1768230447472,1768230466363,1768233183001,1769622770832,1770198304877,1771931389038,1786372853926,1786372952836,1786372964127,1786372985313,1786373005055,1786373094188,1786373109552,1786373194640,1786373238661,1786373250163,1786373271482,1786373284847,1786373364369,1786373464939,1786960429402,1786961021913,1786961040347,1786961110046,1786961130295,1786961149467,1786961178460,1786961549940,1786961573523,1786961605156,1787237726480,1787238018048 or "Id:topo-a-041-1" or "Id:topo-a-041-2" or "Id:topo-a-041-3" or "Id:topo-a-041-4" or "Id:topo-a-041-5" or "Id:topo-a-041-6" or "Id:mesure-a-002-1" or "Id:mesure-a-002-2" or "Id:mesure-a-005-1" or "Id:mesure-a-006-1" or "Id:mesure-a-006-2" or "Id:mesure-e002" or "Id:mesure-e003" or "Id:mesure-a-028-1" or "Id:mesure-a-029-1" or "Id:mesure-a-031-1" or "Id:mesure-a-031-2" or "Id:mesure-a-037-1" or "Id:mesure-a-041-1" or "Id:mesure-a-045-1" or "Id:mesure-a-046-1" or "Id:mesure-a-042-1" or "Id:mesure-a-042-2" or "Id:mesure-a-069-1" or "Id:mesure-a-070-1" or "Id:mesure-a-085-1" or "Id:mesure-a-085-2" or "Id:mesure-a-086-1" or "Id:mesure-a-086-2" or "Id:mesure-a-086-3" or "Id:mesure-a-086-4" or "Id:mesure-a-087-1" or "Id:mesure-a-087-2" or "Id:mesure-a-087-3" or "Id:mesure-a-087-4" or "Id:mesure-a-087-5" or "Id:mesure-a-088-1" or "Id:mesure-a-089-1" or "Id:mesure-a-089-2" or "Id:mesure-a-091-1" or "Id:mesure-a-091-2" or "Id:mesure-a-091-3" or "Id:mesure-a-093-1" or "Id:mesure-a-093-2" or "Id:mesure-a-093-3" or "Id:mesure-a-093-4" or "Id:mesure-a-093-5" or "Id:mesure-a-093-6" or "Id:mesure-a-093-7" or "Id:mesure-a-095-1" or "Id:mesure-a-095-2" or "Id:mesure-a-096-1" or "Id:mesure-a-097-1" or "Id:mesure-a-097-2" or "Id:mesure-a-097-3" or "Id:mesure-a-097-4" or "Id:mesure-a-098-1" or "Id:mesure-a-099-1" or "Id:mesure-a-099-2" or "Id:mesure-a-100-1" or "Id:mesure-a-101-1" or "Id:mesure-a-102-1" or "Id:mesure-a-104-1" or "Id:mesure-a-104-2" or "Id:mesure-a-104-3" or "Id:mesure-a-135-1" or "Id:mesure-a-135-2" or "Id:mesure-a-136-1")
```
Outils → Créer un paquet filtré, coller, décocher “replanifier les cartes selon mes réponses” pour réviser sans perturber le planning Anki.

## Anki — d'abord : le cours des exercices du jour (70 nouvelles)
```
(("Id:mesure-a-011-3" or "Id:mesure-a-012-2" or "Id:mesure-a-013-1" or "Id:mesure-a-013-2" or "Id:mesure-a-014-1" or "Id:mesure-a-042-2" or "Id:mesure-a-025-2" or "Id:mesure-a-025-3" or "Id:mesure-a-016-1" or "Id:mesure-a-016-2" or "Id:mesure-a-016-3" or "Id:mesure-a-016-4" or "Id:mesure-a-016-5" or "Id:mesure-a-085-1" or "Id:mesure-a-085-2" or "Id:mesure-a-086-2" or "Id:mesure-a-086-3" or "Id:mesure-a-086-4" or "Id:mesure-a-087-1" or "Id:mesure-a-087-2" or "Id:mesure-a-087-3" or "Id:mesure-a-087-4" or "Id:mesure-a-087-5" or "Id:mesure-a-088-1" or "Id:mesure-a-089-1" or "Id:mesure-a-089-2" or "Id:mesure-a-135-1" or "Id:mesure-a-135-2" or "Id:mesure-a-136-1" or "Id:mesure-a-090-1" or "Id:mesure-a-090-2" or "Id:mesure-a-091-1" or "Id:mesure-a-091-2" or "Id:mesure-a-091-3" or "Id:mesure-a-092-1" or "Id:mesure-a-092-2" or "Id:mesure-a-092-3" or "Id:mesure-a-093-1" or "Id:mesure-a-093-2" or "Id:mesure-a-093-3" or "Id:mesure-a-093-4" or "Id:mesure-a-093-5" or "Id:mesure-a-093-6" or "Id:mesure-a-093-7" or "Id:mesure-a-094-1" or "Id:mesure-a-094-3" or "Id:mesure-a-095-1" or "Id:mesure-a-095-2" or "Id:mesure-a-096-1" or "Id:mesure-a-097-1" or "Id:mesure-a-097-2" or "Id:mesure-a-097-3" or "Id:mesure-a-097-4" or "Id:mesure-a-098-1" or "Id:mesure-a-099-1" or "Id:mesure-a-099-2" or "Id:mesure-a-100-1" or "Id:mesure-a-101-1" or "Id:mesure-a-102-1" or "Id:mesure-a-069-1" or "Id:mesure-a-070-1" or "Id:mesure-a-103-1" or "Id:mesure-a-103-2" or "Id:mesure-a-104-1" or "Id:mesure-a-104-2" or "Id:mesure-a-104-3" or "Id:mesure-a-105-1" or "Id:mesure-a-105-2" or "Id:mesure-a-065-2" or "Id:mesure-a-066-2") (is:new or (is:learn -is:review))) -is:suspended
```

## Anki — cours, à apprendre ensuite (2 nouvelles + 2 anciennes)
Notions du jour : 34 pour les exercices du jour d'abord, puis 1 dans l'ordre du poly, sur un quota de 28 (chaque notion avec toutes ses cartes). Il reste 392 notions de cours à apprendre (toutes matières) d'ici le 2026-12-24, sur 14 jours de travail.
```
((("Id:proba-a-159-1" or "Id:proba-a-159-2") (is:new or (is:learn -is:review))) or nid:1786961407258,1786961452975) -is:suspended
```
Paquet filtré “replanifier” **coché** : une ancienne carte déjà apprise ne compte réapprise qu'une fois revue (journal d'Anki).

## Anki — exercices à revoir (10 nouvelles)
```
("Id:ex-topo-td1-ex14" or "Id:ex-topo-dm2020-21-ex01" or "Id:ex-topo-uvsq-td1-ex15q1" or "Id:ex-topo-uvsq-td1-ex08" or "Id:ex-topo-uvsq-td1-ex09q2" or "Id:ex-topo-uvsq-td1-ex15q2" or "Id:ex-topo-uvsq-cc1-2024-ex03q3" or "Id:ex-topo-uvsq-cc1-2024-ex03q2" or "Id:ex-topo-uvsq-cc1-2025-ex03q1" or "Id:ex-topo-uvsq-td1-ex12") (is:new or (is:learn -is:review)) -is:suspended
```
Paquet filtré à part : cherche l'attaque avant de retourner la carte.

## Anki — à réviser
- Toutes les cartes dues : `is:due`
- Déjà données, liées aux exercices du jour (45) : `"Id:topo-a-041-1" or "Id:topo-a-041-2" or "Id:topo-a-041-3" or "Id:topo-a-041-4" or "Id:topo-a-041-5" or "Id:topo-a-041-6" or "Id:mesure-a-002-1" or "Id:mesure-a-002-2" or "Id:mesure-a-005-1" or "Id:mesure-a-006-1" or "Id:mesure-a-006-2" or "Id:mesure-e002" or "Id:mesure-e003" or "Id:ex-mes-cc1-2324-ex02" or "Id:ex-mes-td2-ex01" or "Id:ex-mes-cc1-2425-ex03" or "Id:ex-mes-td1-ex06" or "Id:ex-mes-cc1-2324-ex01" or "Id:mesure-a-028-1" or "Id:mesure-a-029-1" or "Id:mesure-a-031-1" or "Id:mesure-a-031-2" or "Id:mesure-a-041-1" or "Id:mesure-a-046-1" or "Id:mesure-a-042-1" or "Id:nid:1765287268013" or "Id:nid:1770198304877" or "Id:nid:1786960429402" or "Id:nid:1768233183001" or "Id:nid:1786372853926" or "Id:nid:1787238018048" or "Id:nid:1786372952836" or "Id:nid:1786372964127" or "Id:nid:1786372985313" or "Id:nid:1768230269315" or "Id:nid:1786373005055" or "Id:nid:1786373238661" or "Id:nid:1786373250163" or "Id:nid:1787237726480" or "Id:nid:1786373271482" or "Id:nid:1786373284847" or "Id:nid:1786373364369" or "Id:nid:1786373194640" or "Id:nid:1768230336717" or "Id:nid:1786373464939"`
- Cartes existantes à revoir, signalées au debrief (paquet filtré, “replanifier” **coché**) :
```
(nid:1669836487205,1670010096810,1675961753648,1675961911585,1675962051717,1675962123806,1675962171840,1676045679161,1683302287382,1684255093862,1768230281515,1768230315204,1768230336717,1786373194640,1786373464939 or "Id:mesure-a-002-1" or "Id:mesure-a-002-2" or "Id:ex-mes-td1-ex06" or "Id:mesure-a-045-1" or "Id:ex-mes-cc1-2324-ex04" or "Id:proba-a-094-1" or "Id:proba-a-094-2" or "Id:proba-a-094-3" or "Id:ex-pro-td1-ex05" or "Id:proba-a-119-1" or "Id:proba-a-119-2" or "Id:proba-a-009-1" or "Id:proba-a-009-2" or "Id:proba-a-009-3" or "Id:ex-pro-td2-ex02" or "Id:ex-pro-td2-ex03" or "Id:ex-pro-uvsq-chap-3-exam-24-25-ex2" or "Id:ex-pro-uvsq-chap-3-exam-23-24-ex3" or "Id:ex-pro-par2425-ex02" or "Id:proba-a-139-1" or "Id:ex-pro-par2425-ex03" or "Id:ex-pro-uvsq-chap-3-ex-8" or "Id:proba-a-030-1" or "Id:proba-a-030-2" or "Id:proba-a-030-3" or "Id:proba-a-030-4" or "Id:ex-pro-uvsq-chap-6-ex-3" or "Id:proba-a-005-1" or "Id:proba-a-005-2" or "Id:proba-a-005-3" or "Id:ex-pro-td2-ex07" or "Id:ex-pro-uvsq-chap-3-ex-7" or "Id:proba-a-019-1" or "Id:proba-a-019-2" or "Id:proba-a-019-3" or "Id:proba-a-019-4" or "Id:proba-a-019-5" or "Id:ex-pro-td4-ex02" or "Id:proba-a-018-1" or "Id:proba-a-018-2" or "Id:proba-a-018-3" or "Id:proba-a-018-4" or "Id:proba-a-018-5" or "Id:proba-a-122-1" or "Id:proba-a-122-2" or "Id:proba-a-144-1" or "Id:ex-pro-td3-ex04" or "Id:ex-pro-uvsq-chap-4-ex-11" or "Id:mesure-a-041-1" or "Id:mesure-a-042-1" or "Id:mesure-a-042-2" or "Id:mesure-a-046-1")
```
- Tous les exercices faits depuis le début, réussis ou non (88 faits, 87 avec carte ; paquet filtré, ordre « Ordre d'ajout », “replanifier” décoché) :
```
"Id:ex-topo-td1-ex04" or "Id:ex-topo-td1-ex06" or "Id:ex-topo-td1-ex05" or "Id:ex-topo-td1-ex08" or "Id:ex-topo-td1-ex09" or "Id:ex-topo-uvsq-td1-ex03q1" or "Id:ex-topo-td1-ex07" or "Id:ex-topo-td1-ex13" or "Id:ex-topo-td1-ex14" or "Id:ex-topo-dm2020-21-ex01" or "Id:ex-topo-uvsq-td1-ex15q1" or "Id:ex-topo-uvsq-td1-ex08" or "Id:ex-topo-uvsq-td1-ex09q2" or "Id:ex-topo-uvsq-td1-ex15q2" or "Id:ex-topo-uvsq-cc1-2024-ex03q3" or "Id:ex-topo-uvsq-td2-ex01q1" or "Id:ex-topo-uvsq-cc1-2025-ex02q1" or "Id:ex-topo-uvsq-cc1-2024-ex03q2" or "Id:ex-topo-uvsq-cc1-2025-ex03q1" or "Id:ex-topo-uvsq-td1-ex12" or "Id:ex-topo-td2-ex02" or "Id:ex-topo-td2-ex05" or "Id:ex-topo-uvsq-cc1-2025-ex00q1" or "Id:ex-topo-td2-ex06" or "Id:ex-topo-td2-ex07" or "Id:ex-topo-td2-ex11" or "Id:ex-topo-uvsq-td2-ex10q1" or "Id:ex-mes-cc1-2324-ex02" or "Id:ex-mes-td2-ex01" or "Id:ex-mes-td3-ex04" or "Id:ex-mes-cc1-2425-ex03" or "Id:ex-mes-td1-ex06" or "Id:ex-mes-cc1-2324-ex01" or "Id:ex-mes-cc1-2526-ex01" or "Id:ex-mes-td2-ex03" or "Id:ex-mes-td2-ex08" or "Id:ex-mes-td3-ex01" or "Id:ex-mes-ex-2526-ex01" or "Id:ex-mes-ex-2425-ex01" or "Id:ex-mes-td4-ex05" or "Id:ex-mes-ex-2425-ex04" or "Id:ex-mes-cc1-2324-ex04" or "Id:ex-mes-td4-ex06" or "Id:ex-mes-cc1-2425-ex04" or "Id:ex-mes-td4-ex04" or "Id:ex-mes-cc1-2526-ex03" or "Id:ex-mod-td1-ex01" or "Id:ex-mod-td1-ex02" or "Id:ex-mod-td1-ex03" or "Id:ex-mod-td1-ex05" or "Id:ex-mod-td1-ex06" or "Id:ex-mod-td1-ex07" or "Id:ex-mod-td1-ex08" or "Id:ex-mod-td2-ex01" or "Id:ex-mod-td2-ex02" or "Id:ex-mod-td2-ex04" or "Id:ex-mod-td2-ex11" or "Id:ex-mod-td2-ex06" or "Id:ex-mod-td2-ex05" or "Id:ex-pro-par2425-ex02" or "Id:ex-pro-par2425-ex01" or "Id:ex-pro-td1-ex05" or "Id:ex-pro-td1-ex07" or "Id:ex-pro-uvsq-chap-1-exam-24-25-ex1" or "Id:ex-pro-uvsq-chap-3-ex-14" or "Id:ex-pro-td2-ex02" or "Id:ex-pro-td2-ex03" or "Id:ex-pro-td2-ex06" or "Id:ex-pro-td1-ex08" or "Id:ex-pro-td2-ex07" or "Id:ex-pro-par2425-ex03" or "Id:ex-pro-exa2425-ex01" or "Id:ex-pro-uvsq-chap-3-ex-7" or "Id:ex-pro-uvsq-chap-3-ex-8" or "Id:ex-pro-uvsq-chap-3-exam-24-25-ex2" or "Id:ex-pro-uvsq-chap-3-exam-23-24-ex3" or "Id:ex-pro-uvsq-chap-4-ex-2" or "Id:ex-pro-td3-ex01" or "Id:ex-pro-td3-ex04" or "Id:ex-pro-td4-ex02" or "Id:ex-pro-td4-ex01" or "Id:ex-pro-td4-ex07" or "Id:ex-pro-uvsq-chap-3-ccr-2024-ex2" or "Id:ex-pro-uvsq-chap-4-ex-11" or "Id:ex-pro-uvsq-chap-6-ex-3" or "Id:ex-pro-uvsq-chap-6-ex-4" or "Id:ex-pro-uvsq-chap-6-exam-24-25-ex6"
```

## Échéance
- Objectif (annales, vital, important vus une première fois) : 88/256 exercices ; au moins 4915 min pour 5410 min de capacité.
- Rythme : il faut 49 exercices vus pour la première fois par semaine (24 jours de travail restants) ; 7 derniers jours : 37, pour 43 tentatives dont 19 réussies seul.
- Projection : **fin le 2027-01-12, après le 2027-01-03**.
- Premier passage restant (exercices jamais vus ; les reprises sont gérées par l'utilisateur) : 4915 min ; capacité jusqu'au 2027-01-03 : 5410 min ; marge : 495 min.
- Temps d'exercices calibré : au moins 205 min par jour de travail (charge restante / jours restants), recalculé à chaque séance : un jour faible relève les suivants.
- Annales : après tous les vitaux et importants vus une fois (toutes matières).
- topologie : 1915 min (annales 965, vital 495, important 455) — **dépasse sa part (1691 min)**
- mesure : 1125 min (annales 0, vital 730, important 395)
- modelisation : 675 min (annales 490, vital 165, important 20)
- proba : 1200 min (annales 400, vital 420, important 380)
- Examens : semaine du 2027-01-04 (dates à confirmer).
