# Historique des règles de `CLAUDE.md`

`CLAUDE.md` donne les règles telles qu'elles sont aujourd'hui, sans date. Ce fichier garde quand elles ont changé. Il n'est pas lu au démarrage. Le détail ligne par ligne est dans git (`git log -p CLAUDE.md`).

| Date | Changement | Section de `CLAUDE.md` |
|---|---|---|
| 07/11/2026 | Une carte déjà exportée peut être corrigée (`cartes.yaml` puis `--reexporter`), à la demande de l'utilisateur | Données et sécurité |
| 08/11/2026 | Fin des nouvelles cartes d'erreurs : une confusion va dans `state/comprehension.yaml` | Cartes Anki |
| 10/11/2026 | Objectif de l'échéance : chaque annale, exercice vital et important réussi seul une fois | Principes |
| 12/11/2026 | Séance d'exercices rapide (l'utilisateur travaille seul, correction en une fois) | Pendant une séance |
| 12/11/2026 | Claude propose la catégorie, l'utilisateur tranche entre `reussi` et `presque` | Principes |
| 12/11/2026 | Une carte par exercice nouveau, réussi ou pas | Cartes Anki |
| 18/11/2026 | Seul ECG compte comme su pour les prérequis L1-L2 | Cartes Anki |
| 21/11/2026 | Incident : le même paquet a été importé sur les deux PC (503 doublons, paquets suffixés « + », supprimés le 24/11) | Cartes Anki |
| 24/11/2026 | Règle « deux PC, un seul import » | Cartes Anki |
| 25/11/2026 | Le poly d'abord : chaque notion du poly de Paris Cité a ses propres cartes | Cartes Anki |
| 26/11/2026 | Dates retirées de `CLAUDE.md` et déplacées ici (tri du contexte) | — |
| 01/12/2026 | NOW.md donne la recherche Anki de tous les exercices faits (paquet filtré), hors limite de 60 lignes | Commandes |
| 02/12/2026 | Carte Preuve : idée en 3-5 lignes puis preuve détaillée justifiée ; corrections d'exercices une étape par ligne | Cartes Anki |
| 02/12/2026 | Recto des cartes Preuve : « Montrer que : <énoncé démontré> » sous le nom | Cartes Anki |
| 02/12/2026 | Cours des exercices du jour d'abord : paquet filtré à part, compté dans le quota (l'ordre du poly complète) ; reprises comprises | PLAN.md (cartes de cours) |
| 03/12/2026 | Rotation des matières : une séance finie le lendemain compte pour son bloc | — (correctif) |
| 04/12/2026 | Annales seulement après tous les vitaux et importants réussis seul ; temps d'exercices calibré chaque jour pour tout finir avant le 03/01 | Principes |
| 04/12/2026 | Le plan ne gère que le premier passage des exercices ; les reprises des exercices déjà vus sont gérées par l'utilisateur | Principes |
| 06/12/2026 | Bilan d'une séance : compte les résultats enregistrés jusqu'à la séance suivante (séance finie le lendemain) ; un exercice prévu déjà vu n'est plus dit « reporté » | — (correctif) |
| 07/12/2026 | Cartes d'exercices : la correction suit la méthode du corrigé officiel pas à pas (étapes sautées complétées et marquées, autre méthode seulement après) ; chaque étape cite la définition, la proposition ou le théorème utilisé, hypothèses vérifiées | FORMATS « Cartes d'exercices », skill debrief |
| 07/12/2026 | Fin des cartes de cours avancée au 24/12 (`fin_cartes`), pour garder 10 jours de révision avant le 03/01 | dispo.yaml |
| 08/12/2026 | Phase d'annales : chaque séance mélange les matières en proportion de ce qui reste (plus de jours de topologie seule à la suite) | — (correctif) |
| 09/12/2026 | Poly complet de mesure : notions UVSQ rattachées au sous-chapitre du poly qui les recoupe (`couverte_par` quand la carte du poly dit la même chose) ; dans un sous-chapitre, les cartes du poly passent avant celles d'une notion UVSQ (`plan.cartes_poly_d_abord`) ; les notions UVSQ d'espaces $L^p$ passent après le chapitre 5 (chapitre 6 du poly, hors programme de l'examen) | FORMATS « Notions » / plan.py |
| 09/12/2026 | `check.py` refuse une carte dont le recto ou le verso contient `$` (Anki n'affiche que \( \) et \[ \]) | — (correctif) |
| 09/12/2026 | Notes de CM : une remarque ou un résultat absent du poly devient une notion à part (source = la note de CM) ; une carte `Preuve :` seulement si la preuve est dans le poly ou dans les notes de CM, sinon aucune (pas de preuve rédigée par Claude) | FORMATS « Règles de rédaction » |
| 09/12/2026 | Tri des doublons UVSQ / Paris Cité en mesure : une carte UVSQ `doublon` d'une carte du poly sort du plan et est suspendue dans Anki après transfert de sa progression (`anki_connect.py transferer`, journal `state/tri_uvsq_mesure.yaml`) ; une carte qui apporte quelque chose (`plus`) reste en second | FORMATS « Notions » / plan.py / anki_connect.py |
| 09/12/2026 | Matière du bloc : la plus chargée en vital + important restant (jamais celle de la veille) ; la modélisation au moins une fois par semaine | PLAN « Matière du jour », dispo.yaml |
| 10/12/2026 | Cartes d'exercices : les arguments importants à écrire sont listés en tête du verso, après l'idée clé | FORMATS « Cartes d'exercices » |
| 12/12/2026 | Quota de cartes de cours en vraies nouvelles : une notion dont les cartes sont toutes déjà commencées dans Anki (vues en avance) ne prend plus de place du quota ni du reste à apprendre | PLAN « Cartes de cours » / plan.py / anki_connect.py |
| 12/12/2026 | Mesure : un paquet Anki par chapitre du poly de Paris Cité ; les cartes des chapitres UVSQ rejoignent le chapitre de leur notion (131 déplacées, paquets UVSQ vides supprimés, annulation dans anki/export/), Lp reste à part en « Chapitre 6 - Espaces Lp (UVSQ) » | cartes.yaml (chapitre) |
| 12/12/2026 | Échéance par matière : la mesure (examen la semaine du 11/01) a ses exercices jusqu'au 10/01 et ses cartes jusqu'au 31/12 ; les autres matières gardent le 03/01 et le 24/12. Calibrage, quota de notions et rythme tiennent chaque échéance ; la rotation pèse la charge par jour restant de la matière ; la mesure ne bloque plus les annales des autres ; après son échéance une matière n'est plus planifiée | PLAN « Échéances par matière », dispo.yaml, plan.py, etat.py |
| 14/12/2026 | Séance pleine : le premier exercice sauté du bloc passe s'il ne dépasse le budget que de 15 min au plus ; s'il reste ensuite 20 min ou plus, une deuxième matière complète la séance (« Complément », la plus chargée par jour restant). `plan.py seance` ne sort plus en erreur quand NOW.md dépasse 60 lignes (avertissement seul) | PLAN « Échéances par matière » (suite), plan.py |
| 14/12/2026 | Cartes d'un coup (`cartes_d_un_coup`, modélisation) : un jour de bloc de la matière, toutes ses cartes de cours encore à apprendre s'ajoutent, sans plafond, pour finir son cours en une séance | PLAN « Cartes d'un coup », dispo.yaml, plan.py |
| 14/12/2026 | Proba : l'examen ne porte que sur les chapitres 1 à 3. Limite de cours `avancement_cours.yaml` à 3.5.5 ; la limite exclut désormais aussi de la charge, de l'objectif, des annales et du quota de cartes (rien n'est supprimé) | PLAN « Limite de cours », plan.py, check.py |
| 15/12/2026 | Topologie : examen final réduit (blocus), jusqu’aux espaces vectoriels normés inclus au plus, peut-être seulement jusqu’aux connexes. Limite de cours `avancement_cours.yaml` à 5.7 : Hilbert et Lp sortent de la charge, de l’objectif, des annales et du quota de cartes (rien n’est supprimé) | avancement_cours.yaml, PLAN « Limite de cours » |
| 15/12/2026 | Topologie : examen le 07/01, exercices jusqu’au 06/01 (`fin_par_matiere`, `examens_par_matiere`) ; ses cartes gardent le 24/12. Ses annales n’attendent plus la mesure ; celles de modélisation et de proba n’attendent plus la topologie | dispo.yaml, PLAN « Échéances par matière » |
| 15/12/2026 | Tout le cours bouclé le 24/12, toutes matières : la mesure perd son échéance de cartes du 31/12. Jours off du 19 au 22/12 : le quota de notions se répartit sur les jours de travail restants (16, 17, 18, 23 et 24/12 : 162 notions, environ 33 par jour) | dispo.yaml (exceptions, fin_cartes_par_matiere), PLAN « Échéances par matière » |
| 15/12/2026 | Cartes d’un coup : modélisation et proba ensemble. Le prochain bloc de l’une (le 16/12 : modélisation) apporte toutes les cartes de cours restantes des deux, la proba dans sa limite (chapitres 1 à 3) | dispo.yaml, plan.py, PLAN « Cartes d’un coup » |
| 15/12/2026 | « Regarde » : une image de la feuille par la caméra du téléphone (Iriun), puis ce qui ne va pas et un indice, jamais la solution | Pendant une séance, Commandes (`tools/regarde.py`) |
| 15/12/2026 | « Regarde » sert autant à corriger la rédaction qu’à donner des indices : une remarque de rédaction (idée juste, forme fausse) ne compte pas comme aide ; seule une erreur ou un blocage mathématique donne un indice, qui compte comme `aide` (palier 1). Il signale aussi les incompréhensions visibles (notion à revoir) et, exercice terminé, donne un avis franc réussi / presque / raté ; l’utilisateur tranche | Pendant une séance (« Regarde ») |
| 15/12/2026 | Proba : examen la semaine du 11/01, exercices jusqu’au 10/01 (comme la mesure) ; seule la modélisation garde `fin` (03/01) | dispo.yaml, PLAN « Échéances par matière » |
| 15/12/2026 | Exercices d'intuition (mesure, proba) : `state/intuition.yaml`, dans l'objectif et la charge de leur matière quelle que soit l'importance, planifiés après la base de la matière et avant son examen blanc, marqués « intuition » dans NOW.md | PLAN « Exercices d'intuition », FORMATS, plan.py |
| 15/12/2026 | Examens blancs datés : dernière année d'annale de chaque matière (copie de l'examen final, complétée par le partiel si trop courte), pas avant J-4 ni après J-2 de l'examen, présentés en conditions réelles chronométrées (mesure : aucun, pas d'annale de Paris Cité) | PLAN « Examens blancs datés », dispo.yaml `examens_blancs_dates`, plan.py |
| 15/12/2026 | Veille d'examen : exception `veille` de dispo.yaml (topologie 06/01, mesure et proba 10/01), aucun exercice nouveau, capacité 0 si toutes les matières actives y sont, section « Veille d'examen » de NOW.md | PLAN « Veille d'examen », FORMATS, etat.py, plan.py |
| 16/12/2026 | Topologie : l’examen final ne porte que sur les espaces métriques et complets. Limite de cours `avancement_cours.yaml` à 2.5 (Baire) : compacts, connexes et EVN sortent de la charge, de l’objectif, des annales et du quota de cartes (rien n’est supprimé) | avancement_cours.yaml, PLAN « Limite de cours » |
