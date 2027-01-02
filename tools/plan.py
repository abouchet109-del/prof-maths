"""Planificateur.

    plan.py seance [--sans-anki]      NOW.md pour maintenant, d'après ce qui a réellement été fait
    plan.py bilan [--date AAAA-MM-JJ]  bilan réel de la séance (à recopier dans le journal)
    plan.py jour --date AAAA-MM-JJ    simulation pour une date du calendrier (hors workflow)

Le plan est organisé en blocs de sous-chapitre : une matière par séance (rotation), les reprises dues
toutes matières confondues (plafonnées), au plus une annale prioritaire, puis le bloc. NOW.md fait 90
lignes au plus. `seance` ignore les jours `off` de dispo.yaml (ils ne servent qu'au calcul de la capacité).

Cartes : si AnkiConnect répond, une carte du système est « vue » si et seulement si elle n'est plus
`is:new` dans Anki (lecture seule) ; sinon on estime d'après state/anki_plan.yaml (journal des cartes
proposées) et les jours travaillés.
"""
from __future__ import annotations

import argparse
import collections
import math
import datetime as dt
import sys
from pathlib import Path

import yaml

import etat as E

JOURS = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]
MAX_LIGNES = 90                # 22/12/2026 : 60 datait d'avant les sections Échéance par matière, examens et cours en avance
DEPASSEMENT_MAX = 15        # 14/12/2026 : minutes de dépassement acceptées pour placer l'exercice suivant du bloc
COMPLEMENT_MIN = 20         # 14/12/2026 : temps resté libre après le bloc à partir duquel on complète par une autre matière
MIN_PAR_NOTION = 10         # durée estimée d'une notion de cours
RESTE_LISIBLE = {E.RESTE: "tout sauf les questions déjà justes"}
SEUL = ("reussi", "presque")  # dernier résultat -> reprise seul dans Anki, hors séance (12/11/2026)
REPRISE_MIN = 10            # minutes au moins pour une reprise partielle (seulement les questions manquées)
REPRISES_MAX_DEFAUT = 30    # minutes de reprises par jour au plus (dispo.yaml : minutes_reprises_max)
CARTES_DEFAUT = 20          # ancien plafond en cartes (remplacé le 23/11/2026 par NOTIONS_DEFAUT)
NOTIONS_DEFAUT = 8          # notions nouvelles par jour au moins (dispo.yaml : notions_par_jour) ; plus si l'échéance l'exige
JOURS_REVISION_CARTES = 7   # toutes les cartes apprises une semaine avant la fin (dispo.yaml : fin_cartes)
EXERCICES_DEFAUT = 10       # cartes d'exercices nouvelles par jour au plus, à part des cartes de cours (dispo.yaml : exercices_par_jour)
ANCIENNES_MAX = 10          # anciennes notes (couverture.yaml) ajoutées par jour aux « à apprendre », hors plafond
LOT_ANKI = 40               # cartes interrogées à la fois dans Anki
TAGS_PRIORITAIRES = {"erreur", "exercice"}   # cartes d'erreurs et d'exercices : toujours en tête de leur liste « à apprendre »
NOMS = {"topologie": "Topologie", "mesure": "Mesure", "proba": "Probabilités", "modelisation": "Modélisation"}
PART_CAPACITE = 1.25 / len(E.MATIERES)   # part de la capacité restante au-delà de laquelle on alerte
# 15/12/2026 : examen blanc daté. Pas avant J-BLANC_DEBUT de l'examen de la matière, et au plus tard à J-BLANC_FIN.
BLANC_DEBUT = 4
BLANC_FIN = 2
DUREE_BLANC = {"topologie": 120, "modelisation": 90, "proba": 90, "mesure": 180}   # minutes d'examen (mesure : 3 h, contrôle final du 05/01/2026)
BLANC_COMPLET = 0.5     # la copie de l'examen final, limitée au programme, doit couvrir au moins cette part de la durée


def contexte(racine=E.RACINE) -> dict:
    """Charge toutes les données nécessaires au plan."""
    racine = Path(racine)
    doublons = charger_doublons(racine)
    return td_au_programme({
        "exercices": E.charger_exercices(racine),
        "resultats": E.charger_resultats(racine),
        "dispo": E.charger_yaml(racine / "state" / "dispo.yaml", {}),
        "notions": E.charger_notions(racine),
        "cartes": [c for c in E.charger_cartes(racine) if c["id"] not in doublons],
        "anki_plan": E.charger_yaml(racine / "state" / "anki_plan.yaml", {}),
        "a_revoir": E.charger_yaml(racine / "state" / "a_revoir.yaml", []),
        "couverture": charger_couverture(racine),
        "anciennes_donnees": E.charger_yaml(racine / "state" / "anki_anciennes.yaml", {}),
        "blocs": E.charger_yaml(racine / "state" / "blocs.yaml", {}),
        "avancement": E.charger_yaml(racine / "state" / "avancement_cours.yaml", {}),
        "seances": E.charger_yaml(racine / "state" / "seance.yaml", {}),
        "exportees": charger_exportees(racine),
        "comprehension": E.charger_yaml(racine / "state" / "comprehension.yaml", {}),
        "points": E.charger_yaml(racine / "state" / "points.yaml", []),
        "intuition": E.charger_yaml(racine / "state" / "intuition.yaml", {}),     # 15/12/2026 (écrit par une autre session)
    })


def td_au_programme(ctx) -> dict:
    """23/12/2026 (`dispo.tous_les_td: true`, demande de l'utilisateur : « même exotiques, durs, on fait tout ») : un
    exercice de TD de Paris Cité dans la limite de cours, secondaire ou exotique, compte comme `important` pour le
    plan (objectif, charge, bloc). Les fichiers ne changent pas ; `importance_fiche` garde la valeur d'origine."""
    if not (ctx.get("dispo") or {}).get("tous_les_td"):
        return ctx
    lim, dernier = ctx.get("avancement") or {}, set(ctx["dispo"].get("en_dernier") or [])      # 01/01/2027 : voir bonus_restants

    def promu(e):
        return (e["id"] not in dernier and e.get("type_source") == "td" and any(s.get("etab") == "paris-cite" for s in e.get("sources") or [])
                and E.categorie(e) in ("secondaire", "exotique")
                and _dans_limite(e.get("sous_chapitre"), lim.get(e.get("matiere"))))
    ids = {e["id"] for e in ctx["exercices"] if promu(e)}
    intu = {m: [x for x in liste or [] if x.get("id") not in ids] for m, liste in (ctx.get("intuition") or {}).items()}
    return {**ctx, "intuition": intu,          # un TD au programme passe avec la base, pas après elle
            "exercices": [{**e, "importance": "important", "importance_fiche": e.get("importance")}
                          if e["id"] in ids else e for e in ctx["exercices"]]}


def cible_programme(dispo, d: dt.date) -> dt.date | None:
    """23/12/2026 (`dispo.fin_programme` : dates croissantes) : la première pas encore passée. Tout le programme (hors
    examens blancs, qui gardent leur fenêtre) et toute la reprise du cours visent cette date."""
    return next((j for j in map(E.en_date, dispo.get("fin_programme") or []) if j >= d), None)


def journee_type(dispo, d: dt.date) -> str:
    """26/12/2026 (demande de l'utilisateur) : `dispo.journee`, en une ligne ; vide avant `des` ou un jour d'examen."""
    j = dispo.get("journee") or {}
    if not j or d < E.en_date(j["des"]) or E.matieres_en_examen(dispo, d):
        return ""
    h = lambda m: f"{m // 60} h {m % 60:02d}" if m >= 60 else f"{m} min"  # noqa: E731
    return (f"Journée type : Anki {h(j['anki'])} (sans les démos, l'examen le plus proche d'abord) · cours {h(j['cours'])} · "
            f"exercices {h(j['exercices'])} · tes reprises {h(j['reprises'])}")


def bonus_restants(ctx, exos, etats, d: dt.date) -> list[dict]:
    """23/12/2026 (`dispo.bonus_vitaux: true`) : exercices `vital` hors programme (au-delà de la limite de cours,
    annales comprises) jamais vus, des matières pas encore examinées. Hors objectif et charge. Ordre : les matières
    mélangées en proportion de ce qui reste, et dans chacune l'ordre du poly (celui des cartes).
    Avant eux, les exercices au programme de `dispo.en_dernier` (01/01/2027, demande de l'utilisateur : les moins utiles pour
    les annales, à ne faire que s'il reste du temps), dans l'ordre de la liste."""
    if not (ctx.get("dispo") or {}).get("bonus_vitaux"):
        return []
    lim, res = ctx.get("avancement") or {}, []
    for m in E.MATIERES:
        if E.fin_matiere(ctx["dispo"], m) < d:
            continue
        es = sorted((e for e in exos if e["matiere"] == m and E.categorie(e) == "vital"
                     and etats[e["id"]]["etat"] == "jamais" and not _dans_limite(e.get("sous_chapitre"), lim.get(m))
                     and e["id"] not in ids_en_plus(ctx)),
                    key=lambda e: (E.cle_sc(e.get("sous_chapitre")), e["ordre"]))
        res += [((k + 0.5) / len(es), E.MATIERES.index(m), e) for k, e in enumerate(es)]
    par_id = {e["id"]: e for e in exos}
    dernier = [par_id[i] for i in ctx["dispo"].get("en_dernier") or [] if i in par_id and etats[i]["etat"] == "jamais"
               and E.fin_matiere(ctx["dispo"], par_id[i]["matiere"]) >= d]
    vus = {e["id"] for e in dernier}
    return dernier + [e for *_, e in sorted(res, key=lambda t: t[:2]) if e["id"] not in vus]


def charger_doublons(racine=E.RACINE) -> set[str]:
    """Cartes UVSQ jugées doublons d'une carte du poly (`state/tri_uvsq_*.yaml`, verdict `doublon`, 09/12/2026) :
    hors du plan (ni apprises, ni comptées dans les notions restantes) ; `anki_connect.py transferer` les suspend
    dans Anki après avoir recopié leur progression sur la carte du poly. Une carte de verdict `plus` reste."""
    ids: set[str] = set()
    for f in sorted((Path(racine) / "state").glob("tri_uvsq_*.yaml")):
        paires = (E.charger_yaml(f, {}) or {}).get("paires") or {}
        ids |= {i for i, e in paires.items() if (e or {}).get("verdict") == "doublon"}
    return ids


def charger_exportees(racine=E.RACINE):
    """Ids des cartes déjà exportées vers Anki (anki/registre.csv) ; None si le registre n'existe pas."""
    f = Path(racine) / "anki" / "registre.csv"
    if not f.exists():
        return None
    return {l.split(";")[0] for l in f.read_text(encoding="utf-8").splitlines()[1:] if l.strip()}


def charger_couverture(racine=E.RACINE) -> dict:
    """notion -> {statut, notes} fusionné sur toutes les matières (matieres/<m>/couverture.yaml)."""
    res = {}
    for m in E.MATIERES:
        res.update(E.charger_yaml(Path(racine) / "matieres" / m / "couverture.yaml", {}) or {})
    return res


def _etats(exos, resultats, d, premier=False):
    """États des exercices au jour `d`. `premier` (dispo `premier_passage`, règle du 04/12/2026) : le plan ne gère
    que le premier passage ; un exercice déjà vu (au moins un résultat) compte comme fini pour le plan (état
    `maitrise`, jamais dû) : l'utilisateur gère lui-même ses reprises."""
    h = E.historique(resultats)
    res = {e["id"]: E.etat_exercice(h.get(e["id"], []), d) for e in exos}
    if premier:
        res = {i: (st if st["etat"] == "jamais" else {**st, "etat": "maitrise", "est_du": False})
               for i, st in res.items()}
    return res


def premier_passage(ctx) -> bool:
    return bool((ctx.get("dispo") or {}).get("premier_passage"))


def _annee(e) -> str:
    return str(e["annale"]["annee"]) if e.get("annale") else ""


def _annale_pc(e) -> bool:
    """Annale prioritaire de Paris Cité. 16/12/2026 : des annales UVSQ du même ressort peuvent aussi être
    prioritaires (mesure, entraînement avant le blanc) ; seules celles de Paris Cité font l'examen blanc."""
    return bool(e.get("annale_prioritaire") and e.get("annale")
                and any(s.get("etab") == "paris-cite" for s in e.get("sources") or []))


def _derniere_annee(exos) -> dict:
    """Année d'annale de Paris Cité la plus récente de chaque matière (annales prioritaires) : examens blancs."""
    res = {}
    for e in exos:
        if _annale_pc(e):
            res[e["matiere"]] = max(res.get(e["matiere"], ""), _annee(e))
    return res


def intuition_ids(ctx) -> dict[str, dict]:
    """Exercices d'intuition (règle du 15/12/2026, `state/intuition.yaml` : `{matiere: [{id, raison}]}`) :
    id -> {matiere, raison}, dans l'ordre du fichier. Fichier absent ou vide : rien."""
    res: dict[str, dict] = {}
    donnees = ctx.get("intuition")
    for m, liste in (donnees.items() if isinstance(donnees, dict) else []):
        for x in liste or []:
            if isinstance(x, dict) and x.get("id"):
                res.setdefault(x["id"], {"matiere": m, "raison": str(x.get("raison") or "")})
    return res


def examens_blancs(ctx, exos, dates: bool) -> dict[str, list[dict]]:
    """Examen blanc de chaque matière : les exercices de sa dernière année d'annale (`_derniere_annee`) dans le
    périmètre du cours. Avec `dates` (dispo `examens_blancs_dates`, 15/12/2026), seulement la copie de l'examen
    final (`nature: exam`) de cette année, si elle existe : un partiel de la même année reste une annale ordinaire
    (sinon le blanc dépasserait de loin la durée de l'examen), sauf si cette copie, limitée au programme, couvre
    moins de BLANC_COMPLET de la durée : on la complète alors par le partiel de la même année (proba : l'examen
    2025-26 n'a qu'un exercice sur trois chapitres). Seules les annales de Paris Cité comptent (`_annale_pc`) :
    une annale UVSQ prioritaire de la même année reste une annale ordinaire. Mesure : le contrôle final du
    05/01/2026 (3 h), reçu le 16/12/2026."""
    res = {}
    for m, annee in _derniere_annee(exos).items():
        es = [e for e in exos if e["matiere"] == m and _annale_pc(e)
              and _annee(e) == annee and dans_perimetre(ctx, e) and dans_limite_blanc(ctx, e)]
        if dates:
            exam = [e for e in es if (e["annale"] or {}).get("nature") == "exam"]
            if exam and sum(e["temps_min"] for e in exam) >= BLANC_COMPLET * duree_blanc(m, es):
                es = exam
        if es:
            res[m] = es
    return res


def dans_limite_blanc(ctx, e) -> bool:
    """16/12/2026 : `dispo.limite_examen_blanc` ({matiere: sous-chapitre}) borne le programme de l'examen d'une
    matière quand sa limite de cours va plus loin. Proba : les ch. 4 et 5 sont travaillés (ils tombent à l'examen
    de mesure), mais l'examen de proba, donc son blanc, ne porte que sur les ch. 1 à 3."""
    return _dans_limite(e.get("sous_chapitre"), (ctx["dispo"].get("limite_examen_blanc") or {}).get(e["matiere"]))


def duree_blanc(m, es) -> int:
    """Durée chronométrée (minutes) : `annale.duree_min` si l'annale la donne, sinon DUREE_BLANC de la matière."""
    d = next((e["annale"]["duree_min"] for e in es if (e.get("annale") or {}).get("duree_min")), None)
    return int(d or DUREE_BLANC.get(m, 120))


def premier_jour_blanc(dispo, m) -> dt.date:
    """Premier jour où l'examen blanc de `m` peut tomber : J-BLANC_DEBUT, ou la date plus tardive choisie par
    l'utilisateur (dispo `examen_blanc_des`, 02/01/2027), repoussé après les jours d'examen."""
    d = E.examen_matiere(dispo, m) - dt.timedelta(BLANC_DEBUT)
    if choix := (dispo.get("examen_blanc_des") or {}).get(m):
        d = max(d, E.en_date(choix))
    while E.matieres_en_examen(dispo, d):
        d += dt.timedelta(1)
    return d


def heures(minutes: int) -> str:
    h, mn = divmod(int(minutes), 60)
    return f"{h} h" + (f" {mn:02d}" if mn else "") if h else f"{mn} min"


# ------------------------------------------------------- modèle de compréhension (state/comprehension.yaml)
NIVEAUX = ["inconnue", "recitee", "fragile", "tenue", "reliee"]
A_CONSOLIDER_MAX = 5        # lignes de la section « À consolider » de NOW.md (puis « + k autres »)


def _comp(ctx) -> dict:
    """notion -> entrée de comprehension.yaml ({} si le fichier est absent ou vide).
    Notions jumelles (`meme_que` de notions.yaml : la même notion dans deux matières) : chaque notion prend
    l'entrée la plus récente (`maj`) entre la sienne et celles de ses jumelles ; la sienne à égalité. Une entrée
    venue d'une jumelle porte `via: <id>`."""
    brut = ((ctx.get("comprehension") or {}).get("notions")) or {}
    res = dict(brut)
    for i, n in (ctx.get("notions") or {}).items():
        cand = ([(i, brut[i])] if i in brut else []) + [(j, brut[j]) for j in n.get("meme_que") or [] if j in brut]
        if cand:
            j, c = max(cand, key=lambda t: str(t[1].get("maj") or ""))     # max garde le premier à égalité
            if j != i:
                res[i] = {**c, "via": j}
    return res


def _ouvertes(c) -> list[dict]:
    return [x for x in c.get("confusions") or [] if x.get("statut") == "ouverte"]


def est_faible(c) -> bool:
    """Niveau `recitee` ou `fragile`, ou une confusion ouverte."""
    return c.get("niveau") in ("recitee", "fragile") or bool(_ouvertes(c))


def est_a_consolider(c) -> bool:
    """Niveau `inconnue`, `recitee` ou `fragile`, ou une confusion ouverte."""
    return c.get("niveau") in ("inconnue", "recitee", "fragile") or bool(_ouvertes(c))


def notions_faibles(ctx) -> set[str]:
    return {i for i, c in _comp(ctx).items() if est_faible(c)}


def _sc_notion(n) -> str:
    return f"{n.get('chapitre')} > {n.get('sous_chapitre')}"


def _meme_sc(a, b) -> bool:
    """Deux sous-chapitres identiques (forme « chapitre > sous-chapitre », ou le sous-chapitre seul)."""
    return a == b or str(a).endswith(" > " + str(b)) or str(b).endswith(" > " + str(a))


def prerequis_par_sc(ctx, m) -> dict[str, list[str]]:
    """Règle (d) : sous-chapitre de la matière `m` -> prérequis L1-L2 qui y sont servis. Un prérequis P est
    rattaché à son propre sous-chapitre et, pour chaque matière où figure un élément (exercice ou notion)
    de son `requis_par`, au premier sous-chapitre (ordre du poly) qui contient l'un de ces éléments."""
    elements = {}
    for e in ctx["exercices"]:
        if e.get("sous_chapitre"):
            elements[e["id"]] = (e["matiere"], e["sous_chapitre"])
    for n in ctx["notions"].values():
        if n.get("chapitre") and n.get("sous_chapitre"):
            elements.setdefault(n["id"], (n["matiere"], _sc_notion(n)))
    res: dict[str, list[str]] = {}
    for n in ctx["notions"].values():
        if not est_prerequis(n):
            continue
        rattaches: dict[str, list[str]] = {}      # matière -> sous-chapitres
        if n.get("sous_chapitre"):
            rattaches.setdefault(n["matiere"], []).append(_sc_notion(n))
        premiers: dict[str, str] = {}
        for x in n.get("requis_par") or []:
            mat, sc = elements.get(x) or (None, None)
            if mat and (mat not in premiers or E.cle_sc(sc) < E.cle_sc(premiers[mat])):
                premiers[mat] = sc
        for mat, sc in premiers.items():
            rattaches.setdefault(mat, []).append(sc)
        for sc in dict.fromkeys(rattaches.get(m, [])):
            res.setdefault(sc, []).append(n["id"])
    return res


def prerequis_de(rattaches, sc) -> list[str]:
    """Prérequis servis au sous-chapitre `sc` (voir prerequis_par_sc)."""
    return list(dict.fromkeys(i for k, ids in rattaches.items() if _meme_sc(k, sc) for i in ids))


# ------------------------------------------------------- sous-chapitres et ligne principale
def exercices_par_sc(exos, m) -> dict:
    """sous-chapitre -> exercices de la matière (hors annales prioritaires), dans l'ordre du poly."""
    res: dict = {}
    for e in exos:
        if e["matiere"] == m and not e.get("annale_prioritaire"):
            res.setdefault(e.get("sous_chapitre"), []).append(e)
    return dict(sorted(res.items(), key=lambda kv: E.cle_sc(kv[0])))


def ligne_principale(es, etats) -> list[dict]:
    """Ligne principale d'un sous-chapitre : les vitaux pas encore acquis, puis les importants jamais tentés."""
    vit = [e for e in es if E.categorie(e) == "vital" and etats[e["id"]]["etat"] not in E.ACQUIS]
    imp = [e for e in es if E.categorie(e) == "important" and etats[e["id"]]["etat"] == "jamais"]
    return vit + imp


def _dans_limite(sc, limite) -> bool:
    """Avancement du cours : jamais de sous-chapitre au-delà du dernier vu en CM (None : pas de limite)."""
    return limite is None or E.cle_sc(sc) <= E.cle_sc(limite)


def dans_perimetre(ctx, e) -> bool:
    """14/12/2026 : un exercice au-delà de la limite de cours de sa matière (`avancement_cours.yaml` ; proba :
    l'examen ne porte que sur les chapitres 1 à 3) n'est ni planifié ni compté dans la charge ou l'objectif.
    16/12/2026 : sauf les exercices nommés par `exercices_en_plus` (charge et objectif ; planifiés à part)."""
    if e.get("id") in ids_en_plus(ctx):
        return True
    return (_dans_limite(e.get("sous_chapitre"), (ctx.get("avancement") or {}).get(e.get("matiere")))
            and not hors_vitaux(ctx, e))


def ids_en_plus(ctx) -> set[str]:
    """16/12/2026 (`dispo.exercices_en_plus` : [{matiere, des, ids}]) : exercices au-delà de la limite de cours gardés
    quand même (topologie : les vitaux d'application, hors annales). Ils comptent dans l'objectif et la charge, ont
    leur propre voie dans le plan à partir de `des`, et ne retardent ni les annales ni l'intuition."""
    return {i for r in (ctx.get("dispo") or {}).get("exercices_en_plus") or [] for i in r["ids"]}


def hors_vitaux(ctx, e) -> bool:
    """16/12/2026 (`dispo.seulement_vitaux_des` : {matiere: sous-chapitre}) : à partir de ce sous-chapitre, seuls les
    exercices `vital` (annales comprises) entrent dans l'objectif, la charge et le planning. Rien n'est supprimé."""
    des = ((ctx.get("dispo") or {}).get("seulement_vitaux_des") or {}).get(e.get("matiere"))
    return bool(des) and E.categorie(e) != "vital" and E.cle_sc(e.get("sous_chapitre")) >= E.cle_sc(des)


# ------------------------------------------------------- cours en avance (hors examen)
def regle_en_avance(ctx, notion_id) -> int | None:
    """16/12/2026 (`dispo.cartes_apres_fin` : [{matiere, des, debut, fin[, cartes_par_jour]}]) : rang de la règle qui reporte après
    `fin_cartes` les cartes de cette notion (sous-chapitre `des` ou après), sinon None."""
    n = (ctx.get("notions") or {}).get(notion_id) or {}
    if not n.get("chapitre") or not n.get("sous_chapitre"):
        return None
    for k, r in enumerate((ctx.get("dispo") or {}).get("cartes_apres_fin") or []):
        if n.get("matiere") == r["matiere"] and E.cle_sc(_sc_notion(n)) >= E.cle_sc(r["des"]):
            return k
    return None


def cartes_en_avance(ctx, k, libres) -> list[str]:
    """Ids des cartes de cours de la règle `k`, dans l'ordre du poly (la limite de cours ne s'applique pas : c'est
    justement ce qui n'est pas à l'examen)."""
    notions = [n for i, n in ctx["notions"].items() if regle_en_avance(ctx, i) == k]
    cours = [c for c in libres if not est_carte_exercice(c)]
    res = []
    for sc in sorted({_sc_notion(n) for n in notions}, key=E.cle_sc):
        res += [c["id"] for c in cartes_poly_d_abord(ctx, cours, {n["id"] for n in notions if _sc_notion(n) == sc})]
    return list(dict.fromkeys(res))


def jour_avant_examen(dispo, j, m) -> bool:
    """`j` peut recevoir des cartes en avance ou des exercices en plus de la matière `m` : un jour de travail (un jour
    d'examen n'en est pas un) qui n'est pas sa veille (16/12/2026 : tout est vu avant la veille)."""
    return E.jour_info(dispo, j)["minutes_exercices"] > 0 and m not in E.veille_matieres(dispo, j)


def sous_chapitre_courant(par_sc, etats, limite=None):
    """Premier sous-chapitre (ordre du poly) qui a encore une ligne principale à faire, sinon None."""
    for sc, es in par_sc.items():
        if _dans_limite(sc, limite) and ligne_principale(es, etats):
            return sc
    return None


def candidats_bloc(par_sc, etats, limite=None, prioritaires=frozenset()) -> list[dict]:
    """Exercices à faire pour le bloc d'une matière, dans l'ordre : à partir du sous-chapitre courant,
    sa ligne principale (jamais tentés ; les « à revoir » reviennent par les reprises), puis celle du
    suivant, etc. Une fois toute la ligne principale épuisée : secondaire et exotique, avec le
    passage de catégorie par sous-chapitre. Dans un sous-chapitre, les exercices `prioritaires` (une notion
    faible) passent d'abord : clé (non prioritaire, catégorie, ordre)."""
    def cle(e):
        return (e["id"] not in prioritaires, E.CATEGORIES.index(E.categorie(e)), e["ordre"])


    if sous_chapitre_courant(par_sc, etats, limite) is not None:
        res = []
        for sc, es in par_sc.items():
            if _dans_limite(sc, limite):
                res += sorted((e for e in ligne_principale(es, etats) if etats[e["id"]]["etat"] == "jamais"),
                              key=cle)
        return res
    res = []
    for sc, es in par_sc.items():
        if not _dans_limite(sc, limite):
            continue
        cat = E.categorie_ouverte(es, etats)
        if cat in ("secondaire", "exotique"):
            res += sorted((e for e in es if E.categorie(e) == cat and etats[e["id"]]["etat"] == "jamais"), key=cle)
    return res


def vitaux_acquis(es, etats) -> tuple[int, int]:
    vit = [e for e in es if E.categorie(e) == "vital"]
    return sum(etats[e["id"]]["etat"] in E.ACQUIS for e in vit), len(vit)


def matiere_du_jour(blocs, resultats, d: dt.date, a_planifier, charge=None, hebdo=None) -> str | None:
    """Rotation : matière suivante dans E.CYCLE après celle du dernier bloc effectivement travaillé
    (date antérieure à `d` avec au moins un résultat). On saute une matière sans rien à planifier.

    `charge` (règle du 09/12/2026, dispo `rotation_ponderee`) : minutes restantes par matière ; on prend la matière
    qui a le plus de travail restant, jamais celle du dernier bloc travaillé (sauf si c'est la seule). `hebdo` :
    matières qui ont au moins un bloc par semaine : si leur dernier bloc travaillé date de 6 jours ou plus (ou
    n'existe pas), elles passent en premier."""
    travaillees = {E.en_date(r["date"]) for r in resultats}
    # Deuxième séance du même jour (relecture du 04/12/2026) : on garde la matière déjà choisie ce jour-là, sinon
    # les résultats de la première séance feraient changer la matière.
    aujourd_hui = next((v.get("matiere") for k, v in (blocs or {}).items() if E.en_date(k) == d), None)
    if aujourd_hui and d in travaillees:
        if a_planifier.get(aujourd_hui):
            return aujourd_hui
        anterieurs = [(d, {"matiere": aujourd_hui})]          # bloc du jour travaillé et épuisé : on part de lui
    else:
        # Une séance peut finir le lendemain (01/12/2026 : bloc du 01, résultats datés du 02) : un bloc est travaillé
        # s'il y a un résultat entre sa date et le bloc suivant ; pour le dernier, jusqu'à `d` inclus (séance
        # finie après minuit et nouvelle séance le même jour).
        dates = sorted(E.en_date(k) for k in (blocs or {}) if E.en_date(k) < d)
        suivant = {k: (dates[i + 1] if i + 1 < len(dates) else d + dt.timedelta(1)) for i, k in enumerate(dates)}
        anterieurs = [(E.en_date(k), v) for k, v in (blocs or {}).items()
                      if E.en_date(k) < d and any(E.en_date(k) <= t < suivant[E.en_date(k)] for t in travaillees)]
    debut = 0
    veille = None
    if anterieurs:
        m = max(anterieurs, key=lambda t: t[0])[1].get("matiere")
        veille = m
        if m in E.CYCLE:
            debut = (E.CYCLE.index(m) + 1) % len(E.CYCLE)
    if charge is not None:
        ordre = [E.CYCLE[(debut + k) % len(E.CYCLE)] for k in range(len(E.CYCLE))]
        possibles = [m for m in ordre if a_planifier.get(m) and m != veille] or \
                    [m for m in ordre if a_planifier.get(m)]
        if not possibles:
            return None
        for m in hebdo or []:
            if m in possibles:
                derniers = [k for k, v in anterieurs if v.get("matiere") == m]
                if not derniers or (d - max(derniers)).days >= 6:
                    return m
        return max(possibles, key=lambda m: (charge.get(m, 0), -ordre.index(m)))
    for k in range(len(E.CYCLE)):
        m = E.CYCLE[(debut + k) % len(E.CYCLE)]
        if a_planifier.get(m):
            return m
    return None


# ------------------------------------------------------------------ échéance (calcul)
def bilan(ctx, d: dt.date, exos, etats, info=None) -> dict:
    """Minutes restantes (annales + vital + important non maîtrisés), par matière, contre la capacité.

    Recalculé à chaque plan d'après les résultats et la date. Secondaire et exotique n'y comptent jamais :
    c'est ce qu'on coupe en premier si la marge est négative (les annales, elles, ne sont jamais coupées).
    `info` : budget réel du jour `d` si on y travaille alors que le calendrier le dit off (séance)."""
    par = {m: {"annales": 0, "vital": 0, "important": 0} for m in E.MATIERES}
    intu = intuition_ids(ctx)
    for e in exos:
        if etats[e["id"]]["etat"] == "maitrise" or not dans_perimetre(ctx, e):
            continue
        if e["id"] in intu:           # 15/12/2026 : l'intuition entre dans l'objectif quelle que soit l'importance
            par[e["matiere"]]["intuition"] = par[e["matiere"]].get("intuition", 0) + e["temps_min"]
        elif e.get("annale_prioritaire"):
            par[e["matiere"]]["annales"] += e["temps_min"]
        elif E.categorie(e) in ("vital", "important"):
            par[e["matiere"]][E.categorie(e)] += e["temps_min"]
    dispo = ctx["dispo"]
    fin = E.fin_globale(dispo)
    minutes = [E.jour_info(dispo, j)["minutes_exercices"] for j in E.jours(d, fin)]
    if info is not None and minutes:
        minutes[0] = info["minutes_exercices"]
    fixes = [bool(E.jour_info(dispo, j).get("fixe")) for j in E.jours(d, fin)]     # 22/12/2026 : jour d'examen, non calibré
    # Échéances par matière (règle du 12/12/2026) : une matière dont l'échéance est passée n'est plus planifiée,
    # sa charge ne compte plus ; chaque échéance D doit tenir la charge des matières qui finissent au plus tard à D.
    fins = {m: E.fin_matiere(dispo, m) for m in E.MATIERES}
    actives = [m for m in E.MATIERES if fins[m] >= d]
    total = sum(sum(par[m].values()) for m in actives)
    groupes = []
    jours_liste = list(E.jours(d, fin))
    for D in sorted({fins[m] for m in actives}):
        n = (D - d).days + 1
        ms = [m for m in actives if fins[m] <= D]
        # 15/12/2026 : un jour où toutes les matières du groupe sont en veille d'examen ne compte pas pour lui
        mins = [x if not (v := E.veille_matieres(dispo, j)) or any(m not in v for m in ms) else 0
                for x, j in zip(minutes[:n], jours_liste[:n])]
        groupes.append({"fin": D, "charge": sum(sum(par[m].values()) for m in ms), "minutes": mins,
                        "fixe": sum(x for x, f in zip(mins, fixes) if f),
                        "jours": sum(1 for x, f in zip(mins, fixes) if x > 0 and not f)})
    # 23/12/2026 : échéance commune du programme (`fin_programme`), hors examens blancs.
    D = cible_programme(dispo, d)
    if D and actives:
        bl = {e["id"] for es in examens_blancs(ctx, exos, True).values() for e in es} \
            if dispo.get("examens_blancs_dates") else set()
        n = (D - d).days + 1
        groupes.append({"fin": D, "minutes": minutes[:n], "fixe": sum(x for x, f in zip(minutes[:n], fixes) if f),
                        "jours": sum(1 for x, f in zip(minutes[:n], fixes) if x > 0 and not f),
                        "charge": sum(e["temps_min"] for e in exos if e["matiere"] in actives and e["id"] not in bl
                                      and etats[e["id"]]["etat"] != "maitrise" and dans_perimetre(ctx, e)
                                      and dans_objectif(e, ctx))})
    # Calibrage (demande du 04/12/2026 : « je travaille plus s'il le faut ») : chaque jour de travail reçoit au moins
    # la charge restante divisée par le nombre de jours de travail restants, pour tout finir avant `fin` ; avec des
    # échéances par matière, le plus exigeant des groupes (charge jusqu'à D / jours jusqu'à D).
    besoin = max((math.ceil(max(0, g["charge"] - g["fixe"]) / g["jours"]) for g in groupes if g["jours"]), default=0) \
        if dispo.get("calibrer_exercices") else 0
    besoin_brut = besoin
    if dispo.get("minutes_exercices_max"):           # relecture du 04/12/2026 : plafond, avec alerte au-delà
        besoin = min(besoin, dispo["minutes_exercices_max"])

    def cap(ms):
        return sum(m if f else max(m, besoin) if m > 0 else 0 for m, f in zip(ms, fixes))

    capacite = cap(minutes)
    marge = min((cap(g["minutes"]) - g["charge"] for g in groupes), default=capacite - total)
    return {"par": par, "total": total, "capacite": capacite, "marge": marge, "fin": fin, "fins": fins,
            "besoin_jour": besoin, "besoin_brut": besoin_brut}


def jours_travail(dispo, d: dt.date, fin: dt.date, matieres=None) -> int:
    """Jours de travail (minutes d'exercices > 0) de `d` à `fin` inclus. `matieres` (15/12/2026) : un jour où
    toutes ces matières sont en veille d'examen ne compte pas pour elles."""
    def utile(j):
        if E.jour_info(dispo, j)["minutes_exercices"] <= 0:
            return False
        v = E.veille_matieres(dispo, j) if matieres else None
        return not (v and all(m in v for m in matieres))
    return sum(1 for j in E.jours(d, fin) if utile(j))


# ------------------------------------------------------------------ plan du jour
def phase_annales(exos, etats, fins=None, jusqu_a=None) -> bool:
    """Vrai quand tous les exercices vitaux et importants hors annales, toutes matières, sont réussis seul
    une fois (état acquis ou maîtrisé) : les annales peuvent commencer (règle du 04/12/2026).
    `fins`, `jusqu_a` (12/12/2026) : seules comptent les matières dont l'échéance n'est pas après `jusqu_a`
    (la mesure, examinée une semaine plus tard, ne bloque pas les annales des autres)."""
    return all(etats[e["id"]]["etat"] in E.ACQUIS for e in exos
               if not e.get("annale_prioritaire") and E.categorie(e) in ("vital", "important")
               and (jusqu_a is None or fins[e["matiere"]] <= jusqu_a))


def annale_eligible(e, d: dt.date, dispo, courants, limites, marge: int) -> bool:
    """Une annale n'est éligible que si son sous-chapitre est déjà passé dans sa matière (avant le
    sous-chapitre courant), sauf à partir de `annales_libres_des` ou si la marge est négative."""
    libres = dispo.get("annales_libres_des")
    if marge < 0 or (libres and d >= E.en_date(libres)):
        return True
    m, sc = e["matiere"], e.get("sous_chapitre")
    courant = courants.get(m)
    if courant is None:        # ligne principale épuisée dans la limite du cours
        return _dans_limite(sc, limites.get(m))
    return E.cle_sc(sc) < E.cle_sc(courant)


def info_seance(dispo, d: dt.date) -> dict:
    """Budget d'une séance lancée le jour `d` : un jour `off` ou hors période ne bloque rien, la séance
    a le budget normal (les jours de quota gardent le leur)."""
    info = E.jour_info(dispo, d)
    if info["off"]:
        info.update(off=False, raison="séance hors calendrier (" + info["raison"] + ")",
                    minutes_exercices=dispo["minutes_exercices_jour"], minutes_cours=dispo["minutes_cours_jour"])
    return info


def reprise_partielle(e, etat_q, pts=None) -> dict:
    """Reprise d'un exercice à revoir dont des questions sont déjà justes : seulement les autres
    (09/11/2026). Copie de l'exercice avec `a_refaire` et un temps au prorata, 10 min au moins."""
    if not etat_q:
        return e
    refaire = [q for q, v in etat_q.items() if v != "reussi"]
    if not refaire:
        return e
    if len(refaire) == len(etat_q):            # rien de juste : exercice entier, mais on dit où ça a bloqué
        return {**e, "a_refaire": refaire, "points": pts or {}, "questions_justes": []} if pts else e
    temps = min(e["temps_min"], max(REPRISE_MIN, math.ceil(e["temps_min"] * len(refaire) / len(etat_q))))
    return {**e, "temps_min": temps, "a_refaire": refaire, "points": pts or {},
            "questions_justes": [q for q in etat_q if q not in refaire]}


def plan_jour(ctx, d: dt.date, resultats=None, seance=False) -> dict:
    """Plan : reprises, au plus une annale prioritaire, puis le bloc de la matière du jour.
    `seance=True` : plan complet même un jour off du calendrier."""
    resultats = ctx["resultats"] if resultats is None else resultats
    info = info_seance(ctx["dispo"], d) if seance else E.jour_info(ctx["dispo"], d)
    exos = [e for e in ctx["exercices"] if E.planifiable(e)]
    etats = _etats(exos, resultats, d, premier_passage(ctx))
    plan = {"date": d, "info": info, "items": [], "minutes": 0, "etats": etats, "exos": exos,
            "matiere": None, "sous_chapitre": None, "vitaux": None, "courants": {},
            "bilan": bilan(ctx, d, exos, etats, info if seance else None), "seance": seance,
            "dernier_jour": max((E.en_date(r["date"]) for r in resultats if E.en_date(r["date"]) < d), default=None)}
    # 15/12/2026 : veille de toutes les matières actives ; 17/12/2026 : jour d'examen : aucun exercice.
    if info["off"] or info.get("veille_jour"):
        return plan
    if plan["bilan"]["besoin_jour"] > info["minutes_exercices"] and not info.get("fixe"):
        info = plan["info"] = {**info, "minutes_exercices": plan["bilan"]["besoin_jour"], "calibre": True}
    restant = info["minutes_exercices"]
    ids = set()

    def ajouter(e, genre) -> bool:
        nonlocal restant
        if e["id"] in ids or e["temps_min"] > restant:      # ne tient pas : sauté
            return False
        ids.add(e["id"])
        restant -= e["temps_min"]
        plan["items"].append((e, genre))
        plan["minutes"] += e["temps_min"]
        return True

    # 15/12/2026 : une matière en veille d'examen n'a aucun exercice ce jour-là ; l'intuition (state/intuition.yaml)
    # a sa propre voie, après la base de la matière : la base (bloc, annales) ne la voit pas.
    veille = set(info.get("veille") or []) | set(info.get("examen_jour") or [])
    exos_tous = [e for e in exos if e["matiere"] not in veille and not hors_vitaux(ctx, e)]
    intu = intuition_ids(ctx)
    plus = ids_en_plus(ctx)
    exos = [e for e in exos_tous if e["id"] not in intu and e["id"] not in plus]
    limites = ctx.get("avancement") or {}
    par_sc = {m: exercices_par_sc(exos, m) for m in E.MATIERES}
    courants = {m: sous_chapitre_courant(par_sc[m], etats, limites.get(m)) for m in E.MATIERES}
    faibles = notions_faibles(ctx)
    prio = {e["id"] for e in exos if faibles & set(e.get("notions") or [])}     # règle (c)
    cands = {m: candidats_bloc(par_sc[m], etats, limites.get(m), prio) for m in E.MATIERES}
    plan["courants"] = courants

    # (a) reprises dues, toutes matières : à revoir d'abord, puis les plus en retard ; plafonnées.
    # La plus urgente passe même si elle dépasse seule le plafond (sinon elle ne serait jamais reprise).
    plafond = ctx["dispo"].get("minutes_reprises_max", REPRISES_MAX_DEFAUT)
    dus = [e for e in exos_tous if etats[e["id"]]["est_du"]]
    dus.sort(key=lambda e: (etats[e["id"]]["etat"] != "a_revoir", e["id"] not in prio, etats[e["id"]]["du"], e["ordre"]))
    reprises = 0
    qmap, pmap = E.questions(resultats, d), E.points(resultats, d)
    plan["anki_seul"] = []
    for e in dus:
        dern = etats[e["id"]]["dernier"]
        if dern and dern[1] in SEUL:        # 12/11/2026 : réussi ou presque -> reprise seul dans Anki, hors séance
            if etats[e["id"]]["etat"] == "a_revoir":
                e = reprise_partielle(e, qmap.get(e["id"]), pmap.get(e["id"]))
            plan["anki_seul"].append(e)
            continue
        if etats[e["id"]]["etat"] == "a_revoir":
            e = reprise_partielle(e, qmap.get(e["id"]), pmap.get(e["id"]))
        if reprises and reprises + e["temps_min"] > plafond:
            continue
        if ajouter(e, "reprise"):
            reprises += e["temps_min"]

    # (b) au plus une annale prioritaire jamais tentée, si son sous-chapitre est passé ;
    # la dernière année de chaque matière = examen blanc, réservé à la période quota.
    derniere = _derniere_annee(plan["exos"])
    dates = bool(ctx["dispo"].get("examens_blancs_dates"))
    blancs = examens_blancs(ctx, plan["exos"], dates)
    bl_ids = {e["id"] for es in blancs.values() for e in es}

    def blanc(e):
        if dates:      # 15/12/2026 : le blanc est la copie de l'examen final de la dernière année (examens_blancs)
            return e["id"] in bl_ids
        return _annale_pc(e) and _annee(e) == derniere.get(e["matiere"])

    marge = plan["bilan"]["marge"]
    fin_annales = ctx["dispo"].get("annales_a_la_fin")
    fins = plan["bilan"]["fins"]
    exos_p = [e for e in exos if dans_perimetre(ctx, e)]      # 14/12/2026 : limite de cours (proba : ch. 1 à 3)
    plan["phase_annales"] = phase_annales(exos_p, etats, fins, E.fin_base(ctx["dispo"])) if fin_annales else None

    # (b0) 15/12/2026 : examen blanc daté (dispo `examens_blancs_dates`). Jamais avant J-BLANC_DEBUT de l'examen de la
    # matière ; à partir de là, il passe en tête chaque jour jusqu'à ce qu'il soit fait (visé : au plus tard J-BLANC_FIN).
    # Un seul par jour, l'examen le plus proche d'abord ; entier, même s'il dépasse un peu le budget du jour.
    if dates and not info.get("examen_jour"):      # jamais un examen blanc un jour d'examen (16/12/2026)
        prets = []
        for m, es in blancs.items():
            examen = E.examen_matiere(ctx["dispo"], m)
            reste_m = [e for e in es if etats[e["id"]]["etat"] == "jamais"]
            if m in veille or fins.get(m, d) < d or not reste_m or not (premier_jour_blanc(ctx["dispo"], m) <= d < examen):
                continue
            prets.append((d > examen - dt.timedelta(BLANC_FIN), examen, E.MATIERES.index(m), m, reste_m))
        if prets:      # d'abord ceux dont la fenêtre J-4..J-2 est encore ouverte, l'examen le plus proche en premier
            _, examen, _, m, reste_m = min(prets, key=lambda t: t[:3])
            besoin = sum(e["temps_min"] for e in reste_m)
            if besoin > restant:
                info = plan["info"] = {**info, "minutes_exercices": info["minutes_exercices"] + besoin - restant}
                restant = besoin
            for e in reste_m:
                ajouter(e, "blanc")
            plan["blanc"] = {"matiere": m, "annee": derniere[m], "examen": examen, "duree": duree_blanc(m, blancs[m]),
                             "complete": len({e["annale"].get("nature") for e in blancs[m]}) > 1}

    # (b0 bis) 16/12/2026 : exercices au-delà de la limite de cours (dispo `exercices_en_plus`), à partir de `des`
    # (quand leurs cartes de cours arrivent), répartis en minutes sur les jours restants : finis avant la veille.
    for r in ctx["dispo"].get("exercices_en_plus") or []:
        m = r["matiere"]
        if d < E.en_date(r["des"]) or m in veille or fins.get(m, d) < d:
            continue
        reste_m = sorted((e for e in exos_tous if e["id"] in r["ids"] and etats[e["id"]]["etat"] == "jamais"),
                         key=lambda e: (E.cle_sc(e.get("sous_chapitre")), e["ordre"]))
        jours = max(1, sum(jour_avant_examen(ctx["dispo"], j, m) for j in E.jours(d, fins[m])))
        part, pris = sum(e["temps_min"] for e in reste_m) / jours, 0
        for e in reste_m:
            if pris >= part:
                break
            if e["temps_min"] > restant:      # le budget s'allonge : ces exercices ne doivent pas glisser après la veille
                info = plan["info"] = {**info,
                                       "minutes_exercices": info["minutes_exercices"] + e["temps_min"] - restant}
                restant = e["temps_min"]
            if ajouter(e, "application"):
                pris += e["temps_min"]

    # (b1) 15/12/2026 : exercices d'intuition (state/intuition.yaml) : une matière n'y passe qu'une fois tous ses vitaux,
    # importants et annales (hors examen blanc) vus ; ils passent avant son examen blanc, quelle que soit leur importance.
    for m in E.CYCLE:
        if not any(v["matiere"] == m for v in intu.values()) or m in veille or fins.get(m, d) < d:
            continue
        base = [e for e in exos_p if e["matiere"] == m and e["id"] not in bl_ids
                and (e.get("annale_prioritaire") or E.categorie(e) in ("vital", "important"))]
        if all(etats[e["id"]]["etat"] in E.ACQUIS for e in base):
            for e in exos_tous:
                if e["id"] in intu and intu[e["id"]]["matiere"] == m and etats[e["id"]]["etat"] == "jamais" \
                        and dans_perimetre(ctx, e):
                    ajouter(e, "intuition")
    if dates:
        annales_filtre = lambda es: [e for e in es if e["id"] not in bl_ids]    # noqa: E731
    else:
        annales_filtre = lambda es: es                                          # noqa: E731
    if fin_annales:
        # Règle du 04/12/2026 : aucune annale tant qu'un exercice vital ou important (hors annales), toutes
        # matières, n'est pas réussi seul une fois ; ensuite, les annales remplissent la séance.
        # 12/12/2026 : « toutes matières » = celles dont l'échéance n'est pas après celle de l'annale.
        ouvertes = {m: phase_annales(exos_p, etats, fins, fins[m]) for m in E.MATIERES}
        annales = [e for e in exos_p if e.get("annale_prioritaire") and etats[e["id"]]["etat"] == "jamais"
                   and ouvertes.get(e["matiere"], plan["phase_annales"])]
    else:
        annales = [e for e in exos if e.get("annale_prioritaire") and etats[e["id"]]["etat"] == "jamais"
                   and annale_eligible(e, d, ctx["dispo"], courants, limites, marge)]
        if not info["quota"]:
            annales = [e for e in annales if not blanc(e)]
    # examens blancs en dernier, puis les années les plus récentes d'abord
    def ordonner_annales(annales):
        annales = sorted(annales, key=lambda e: (blanc(e), -int(_annee(e)[:4] or 0), e["ordre"]))
        if not fin_annales:
            return annales
        # Règle du 08/12/2026 : en phase d'annales, chaque séance mélange les matières en proportion de ce qui
        # reste (rang dans sa matière / nombre restant), pour qu'aucune matière ne remplisse seule deux jours de
        # suite et que toutes finissent ensemble ; dans une matière, l'ordre ci-dessus (examen blanc en dernier).
        rang, nb = {}, collections.Counter(e["matiere"] for e in annales)
        vus_m = collections.Counter()
        # 23/12/2026 : rang en jours, d'après les jours de travail jusqu'à l'échéance de la matière (la topologie, examinée
        # la première, passe assez tôt) ; même échéance partout = même ordre qu'avant.
        jours_m = {m: max(1, jours_travail(ctx["dispo"], d, fins[m], [m])) for m in nb}
        for e in annales:
            rang[e["id"]] = (vus_m[e["matiere"]] + 0.5) / nb[e["matiere"]] * jours_m[e["matiere"]]
            vus_m[e["matiere"]] += 1
        return sorted(annales, key=lambda e: (rang[e["id"]], E.MATIERES.index(e["matiere"]) if e["matiere"] in E.MATIERES else 9))
    annales = ordonner_annales(annales)
    annales = annales_filtre([e for e in annales if fins.get(e["matiere"], d) >= d and dans_perimetre(ctx, e)])   # 12/12, 14/12/2026
    for e in annales:
        if ajouter(e, "annale " + _annee(e)) and not info["quota"] and not fin_annales:
            break   # hors période quota : une annale par jour au plus

    # (c) le bloc : ligne principale du sous-chapitre courant de la matière du jour, puis des suivants
    # Relecture du 04/12/2026 : avec l'objectif calibré, la rotation ne prend que les matières qui ont encore de
    # l'objectif (ligne principale) ; le secondaire et l'exotique seulement quand il n'y en a plus nulle part.
    objectif = {k: v for k, v in cands.items() if courants.get(k) is not None}
    rotation = objectif if (fin_annales or ctx["dispo"].get("calibrer_exercices")) and objectif else cands
    rotation = {k: v for k, v in rotation.items() if fins.get(k, d) >= d}   # 12/12/2026 : échéance passée
    bonus = bonus_restants(ctx, exos_tous, etats, d)      # 23/12/2026 : le bonus passe avant le secondaire et l'exotique
    if bonus and not objectif:
        rotation = {}
    # 17/12/2026 (demande de l'utilisateur) : `matieres_du_jour` {date: [matières]} restreint le bloc et son
    # complément de ce jour-là à ces matières (le plan choisit parmi elles comme d'habitude).
    impose = next((v for k, v in (ctx["dispo"].get("matieres_du_jour") or {}).items() if E.en_date(k) == d), None)
    if impose:
        rotation = {k: v for k, v in rotation.items() if k in impose}
    if fin_annales and plan["phase_annales"] and restant < min((e["temps_min"] for e in exos), default=0):
        rotation = {}
    charge = None
    if ctx["dispo"].get("rotation_ponderee"):     # règle du 09/12/2026 : la matière la plus chargée d'abord
        # 12/12/2026 : rapportée aux jours de travail jusqu'à l'échéance de la matière (rythme requis), pour
        # qu'une matière examinée plus tard s'étale ; même échéance partout = même ordre qu'avant.
        par = plan["bilan"]["par"]
        a_part = collections.Counter()      # 16/12/2026 : les exercices en plus ont leur voie, pas celle du bloc
        for e in exos_tous:
            if e["id"] in plus and etats[e["id"]]["etat"] != "maitrise" and E.categorie(e) in ("vital", "important"):
                a_part[e["matiere"]] += e["temps_min"]
        # 23/12/2026 : avec `fin_programme`, les annales à venir comptent aussi (elles attendent la fin du bloc de la
        # matière : la topologie doit finir ses TD assez tôt pour avoir le temps de ses annales).
        an = collections.Counter()
        if cible_programme(ctx["dispo"], d) or ctx["dispo"].get("tous_les_td"):      # 26/12/2026 : aussi quand chaque matière va jusqu'à son examen
            for e in exos_p:
                if e.get("annale_prioritaire") and etats[e["id"]]["etat"] == "jamais" and courants.get(e["matiere"]):
                    an[e["matiere"]] += e["temps_min"]
        charge = {k: (v["vital"] + v["important"] + an[k] - a_part[k]) / max(1, jours_travail(ctx["dispo"], d, fins[k], [k]))
                  for k, v in par.items()}
    m = matiere_du_jour(ctx.get("blocs"), resultats, d, rotation, charge,
                        ctx["dispo"].get("au_moins_une_fois_par_semaine"))
    if m:
        # un exercice qui ne tient pas est sauté, mais le bloc ne saute pas à un sous-chapitre plus loin
        butee = saute = None
        for e in cands[m]:
            if butee is not None and E.cle_sc(e.get("sous_chapitre")) > E.cle_sc(butee):
                break
            if not ajouter(e, "bloc") and butee is None and e["id"] not in ids:
                butee, saute = e.get("sous_chapitre"), e
        # 14/12/2026 (séance du 14/12 : 115/180 min, l'exercice suivant faisait 70 min pour 65 libres) : le premier
        # exercice sauté passe quand même s'il ne dépasse le budget que de DEPASSEMENT_MAX minutes au plus.
        if saute is not None and 0 < saute["temps_min"] - restant <= DEPASSEMENT_MAX:
            plan["depassement"] = saute["temps_min"] - restant
            restant = saute["temps_min"]
            ajouter(saute, "bloc")
        # 14/12/2026 : s'il reste au moins COMPLEMENT_MIN minutes, on complète avec la ligne principale d'une
        # deuxième matière (la plus chargée par jour restant, sinon l'ordre du cycle), sans dépassement.
        autres = [k for k in E.CYCLE if k != m and rotation.get(k)]
        if restant >= COMPLEMENT_MIN and autres:
            m2 = max(autres, key=lambda k: charge.get(k, 0)) if charge else autres[0]
            butee = None
            for e in cands[m2]:
                if butee is not None and E.cle_sc(e.get("sous_chapitre")) > E.cle_sc(butee):
                    break
                if not ajouter(e, "complément") and butee is None and e["id"] not in ids:
                    butee = e.get("sous_chapitre")
            if any(g == "complément" for _, g in plan["items"]):
                plan["complement"] = m2
        bloc = [e for e, g in plan["items"] if g == "bloc"]
        sc = bloc[0].get("sous_chapitre") if bloc else courants[m]
        if bloc or sc:      # relecture du 04/12/2026 : pas de matière du jour si rien n'a été placé au bloc
            plan["matiere"], plan["sous_chapitre"] = m, sc
            plan["vitaux"] = vitaux_acquis(par_sc[m].get(sc, []), etats)
    # 22/12/2026 : le jour où la séance voit les derniers vitaux et importants d'une matière, ses annales remplissent
    # le temps qui reste, après le bloc (avant, ce jour restait presque vide : 60 min sur 240 en simulation).
    if fin_annales and premier_passage(ctx) and restant >= COMPLEMENT_MIN and plan["items"]:
        faits = {**etats, **{i: {**etats[i], "etat": "maitrise"} for i in ids}}
        suite = {k for k in E.MATIERES if fins.get(k, d) >= d and not ouvertes.get(k) and (not impose or k in impose)
                 and phase_annales(exos_p, faits, fins, fins[k])}
        for e in ordonner_annales([e for e in exos_p if e.get("annale_prioritaire") and e["matiere"] in suite
                                   and etats[e["id"]]["etat"] == "jamais" and e["id"] not in bl_ids]):
            ajouter(e, "suite " + _annee(e))
    # 23/12/2026 : bonus, seulement quand plus rien du programme n'attend (toutes matières encore à examiner ; un examen
    # blanc attend sa date, il ne bloque pas).
    plan["programme_fini"] = not any(e["id"] not in ids and e["id"] not in bl_ids and etats[e["id"]]["etat"] == "jamais"
                                     and fins.get(e["matiere"], d) >= d and dans_objectif(e, ctx)
                                     and dans_perimetre(ctx, e) for e in exos_tous)
    if plan["programme_fini"]:
        for e in bonus:
            if not impose or e["matiere"] in impose:
                ajouter(e, "bonus")
    return plan


# ------------------------------------------------------------------ cours
def est_prerequis(n) -> bool:
    """Notion `type: prerequis` (L1-L2) : servie avant les notions du poly de son sous-chapitre."""
    return (n or {}).get("type") == "prerequis"


def prerequis_atteint(plan, n) -> bool:
    """Le sous-chapitre du prérequis `n` est atteint dans sa matière (sous-chapitre courant du plan) ; sans
    sous-chapitre courant connu pour la matière, on le considère atteint."""
    courant = (plan.get("courants") or {}).get(n.get("matiere"))
    return courant is None or E.cle_sc(_sc_notion(n)) <= E.cle_sc(courant)


def _dans_sc(n, sc) -> bool:
    return sc in (n.get("sous_chapitre"), f"{n.get('chapitre')} > {n.get('sous_chapitre')}")


def notions_sc(ctx, exos, m, sc, prioritaires=()) -> list[str]:
    """Notions d'un sous-chapitre : les prérequis L1-L2 d'abord, puis celles de ses exercices (les
    `prioritaires` d'abord, puis vital, important…), puis celles de notions.yaml rattachées au sous-chapitre."""
    es = [e for e in exos if e["matiere"] == m and e.get("sous_chapitre") == sc and not e.get("annale_prioritaire")]
    es.sort(key=lambda e: (e["id"] not in prioritaires, E.CATEGORIES.index(E.categorie(e)), e["ordre"]))
    vues = []
    for e in es:
        for n in e.get("notions") or []:
            if n not in vues:
                vues.append(n)
    for n in ctx["notions"].values():
        if n.get("matiere") != m or n["id"] in vues:
            continue
        if _dans_sc(n, sc):
            vues.append(n["id"])
    for i in prerequis_de(prerequis_par_sc(ctx, m), sc):      # règle (d) : prérequis d'une autre matière aussi
        if i not in vues:
            vues.append(i)
    return sorted(vues, key=lambda i: not est_prerequis(ctx["notions"].get(i)))   # tri stable : prérequis en tête


def notions_des_exercices(ctx, plan) -> set[str]:
    """Notions des exercices du jour, plus les prérequis L1-L2 qu'ils utilisent (`requis_par` : un exercice du
    jour, une notion des exercices du jour ou une notion du cours du jour)."""
    ids = {e["id"] for e, _ in plan["items"]}
    res = {n for e, _ in plan["items"] for n in e.get("notions") or []}
    utiles = ids | res
    if plan.get("sous_chapitre") and plan.get("exos") is not None:
        utiles |= {n["id"] for n in cours_du_jour(ctx, plan)}
    return res | {n["id"] for n in ctx["notions"].values() if est_prerequis(n) and utiles & set(n.get("requis_par") or [])}


def cours_du_jour(ctx, plan) -> list[dict]:
    """Notions à lire : celles du sous-chapitre du bloc, dans la limite du temps de cours."""
    if not plan["sous_chapitre"]:
        return []
    n_max = ctx["dispo"].get("notions_cours_jour") or plan["info"]["minutes_cours"] // MIN_PAR_NOTION
    bloc = {e["id"] for e, g in plan["items"] if g == "bloc"}
    vues = notions_sc(ctx, plan["exos"], plan["matiere"], plan["sous_chapitre"], bloc)
    return [ctx["notions"][n] for n in vues if n in ctx["notions"]][:n_max]


def taux_tenue(comp, groupes, debut, n=40) -> float:
    """26/12/2026 (demande de l'utilisateur : tout tenu à temps) : part des notions posées qui sortent tenues, sur les `n`
    dernières (une notion et un jour = un passage), lissée vers 1/2 et jamais sous 0,4. Une notion ratée revient : pour
    en tenir 100, il faut en poser 100 / taux."""
    passages = {}
    for h, ms in groupes.items():
        for p in sorted((p for i in ms for p in (comp.get(i) or {}).get("preuves") or [] if p.get("source") == "cours"),
                        key=lambda p: str(p["date"])):
            if str(p["date"]) >= str(debut):
                passages[str(p["date"]), h] = p.get("verdict") == "juste"
    recents = [ok for _, ok in sorted(passages.items())[-n:]]
    return max(0.4, (sum(recents) + 5) / (len(recents) + 10))


def jours_cours(dispo, d, m) -> int:
    """Jours de cours de la matière `m`, de `d` à l'avant-veille de son examen : la veille d'un examen, le sien compris,
    ne compte pas (elle sert à rattraper ce qui n'est pas tenu)."""
    return sum(1 for j in E.jours(d, E.fin_matiere(dispo, m)) if not E.jour_info(dispo, j)["off"]
               and not E.veille_matieres(dispo, j))


def parts_du_jour(dispo, d, besoins) -> tuple[int, dict]:
    """26/12/2026 (demande de l'utilisateur : le cours de chaque matière étalé jusqu'à son examen, la topologie d'abord).
    `besoins` : {matière: notions à poser, ratés compris}. Le plus petit nombre par jour qui tient toutes les échéances
    (pour chacune : tout ce qui est dû d'ici là / les jours), et la part de chaque matière : son propre rythme pour la
    première échéance, le reste au prorata."""
    ms = sorted((m for m in besoins if besoins[m]), key=lambda m: E.fin_matiere(dispo, m))
    rythme = {m: besoins[m] / max(1, jours_cours(dispo, d, m)) for m in ms}
    nb = max((sum(besoins[x] for x in ms[:k + 1]) / max(1, jours_cours(dispo, d, m)) for k, m in enumerate(ms)), default=0)
    autres = sum(rythme[m] for m in ms[1:])
    return math.ceil(nb), {m: rythme[m] if m == ms[0] else max(nb - rythme[ms[0]], 0.1) * rythme[m] / autres for m in ms}


REPOS_FRAGILE = 2          # jours avant de reposer une notion pas tenue (26/12/2026) ; un cours raté en exercice passe avant


def cours_rate_en_exercice(c, debut) -> bool:
    """Une confusion ouverte depuis `debut`, montrée par un exercice, et rien de prouvé sur la notion après ce jour-là."""
    preuves = [p for p in (c or {}).get("preuves") or [] if p.get("source") != "annexe"]
    dernier = max((str(p["date"]) for p in preuves), default="")
    return any(str(x["date"]) == dernier >= str(debut) and any(str(p["date"]) == dernier and p.get("source") == "exercice"
                                                              for p in preuves) for x in _ouvertes(c or {}))


def groupes_notions(notions, au_programme) -> dict:
    """26/12/2026 (demande de l'utilisateur : ne plus refaire la même chose sous un autre nom) : {tête: [membres]}. Un
    groupe = une seule question : les jumelles (`meme_que`, deux matières) et les morceaux d'une même notion (`avec: <id>`,
    la démo, l'exemple ou le cas particulier posé avec sa notion). Tête : sans `avec`, la plus reliée, puis l'ordre des ids."""
    parent = {i: i for i in notions}

    def racine(i):
        while parent[i] != i:
            i = parent[i]
        return i
    for i, n in notions.items():
        for j in (n.get("meme_que") or []) + ([n["avec"]] if n.get("avec") else []):
            if j in parent:
                parent[racine(i)] = racine(j)
    par = {}
    for i in au_programme:
        par.setdefault(racine(i), []).append(i)
    return {min(ms, key=lambda i: (bool(notions[i].get("avec")), -len(notions[i].get("meme_que") or []), i)): ms
            for ms in par.values()}


def reprise_cours(ctx, plan) -> dict:
    """23/12/2026 (`dispo.reprise_cours: {debut, apres}`, demande de l'utilisateur) : notions du programme reprises
    chaque jour, pour toutes les tenir à la date de `fin_programme`. À faire : les notions pas encore `tenue` ou `reliee`
    sur une preuve datée de `debut` ou après. Quota = reste / taux de réussite récent (`taux_tenue`) / jours jusqu'à cette
    date, moins ce qui est déjà fait aujourd'hui ; ensuite `apres` notions par jour. `par_examen: true` (26/12/2026) :
    l'échéance est la veille de l'examen de chaque matière (`parts_du_jour`) ; ce jour-là, tout ce qui n'y est pas tenu. Un groupe (`groupes_notions`) compte pour une notion, posée d'un coup, et n'est tenu que si TOUS ses morceaux le sont.
    Ordre (26/12/2026) : les jamais vues (matières mélangées, ordre du poly) et les vues pas encore tenues (la plus
    ancienne d'abord, jamais avant `REPOS_FRAGILE` jours), au prorata de ce qui reste de chaque sorte ; puis celles vues
    hier, celles ratées le jour même, puis les tenues les plus anciennes. `ordre` donne toute la suite (`tools/reprise.py suite`), `notions` la part du jour. Veille d'examen : la matière examinée seulement. `demo` : la notion a une
    démonstration au poly (jamais en mesure : questions de cours sans preuve)."""
    regle = ctx["dispo"].get("reprise_cours")
    d = plan["date"]
    if not regle or d < E.en_date(regle["debut"]) or plan["info"]["off"]:
        return {}
    debut, comp, lim = str(regle["debut"]), _comp(ctx), ctx.get("avancement") or {}
    veille = set(plan["info"].get("veille") or [])
    preuves = {c.get("notion") for c in ctx["cartes"] if not est_carte_exercice(c)
               and ({"preuve", "demonstration"} & set(c.get("tags") or []) or str(c.get("recto") or "").startswith("Preuve"))}

    def derniere(i):
        """Dernier jour où elle a été travaillée ; une notion seulement utilisée en passant (`annexe`) reste à poser."""
        return max((str(p.get("date")) for p in (comp.get(i) or {}).get("preuves") or [] if p.get("source") != "annexe"), default="")

    notions = [n for n in ctx["notions"].values()
               if n.get("sous_chapitre") and n.get("chapitre") and not est_prerequis(n)
               and _dans_limite(_sc_notion(n), lim.get(n["matiere"]))
               and E.examen_matiere(ctx["dispo"], n["matiere"]) > d and (not veille or n["matiere"] in veille)]
    groupes = groupes_notions(ctx["notions"], [n["id"] for n in notions])
    notions = [n for n in notions if n["id"] in groupes]
    vue = {h: max(derniere(i) for i in ms) for h, ms in groupes.items()}
    tenues = {h for h, ms in groupes.items() if vue[h] >= debut
              and all((comp.get(i) or {}).get("niveau") in ("tenue", "reliee") for i in ms)}
    reste = [n for n in notions if n["id"] not in tenues]
    cible = cible_programme(ctx["dispo"], d)
    taux = taux_tenue(comp, groupes, debut)
    nb = max(regle.get("apres") or 0, 0)
    faites = sum(v >= str(d) for v in vue.values())             # plan refait en cours de journée : ce qui reste à faire
    du_m = {m: [n for n in reste if n["matiere"] == m] for m in E.MATIERES}
    parts = {m: len(ns) for m, ns in du_m.items()}
    if regle.get("par_examen"):
        cible = None
        nb, parts = max(nb, len(reste)) if veille else 0, parts
        if not veille:
            nb, parts = parts_du_jour(ctx["dispo"], d, {m: len(ns) / taux for m, ns in du_m.items()})
            nb = max(0, nb - faites)
    elif cible and not veille:
        nb = max(0, math.ceil(len(reste) / taux / max(1, jours_travail(ctx["dispo"], d, cible))) - faites)

    def par_date(ns):
        return sorted(ns, key=lambda n: vue[n["id"]])
    # Les deux derniers jours avant la veille de l'examen d'une matière, une nuit de repos suffit.
    repos = {m: str(d - dt.timedelta(days=1 if (E.fin_matiere(ctx["dispo"], m) - d).days <= 2 and regle.get("par_examen")
                                     else REPOS_FRAGILE)) for m in E.MATIERES}
    nouvelles = [n for n in reste if not vue[n["id"]]]
    anciennes = [n for n in reste if "" < vue[n["id"]] <= repos[n["matiere"]]]
    hier = sorted(par_date(n for n in reste if repos[n["matiere"]] < vue[n["id"]] < str(d)), key=lambda n: E.fin_matiere(ctx["dispo"], n["matiere"]))
    ratees = par_date(n for n in reste if vue[n["id"]] >= str(d))
    # 26/12/2026 (idée de l'utilisateur) : dans chaque matière, même proportion jamais vues / pas encore tenues chaque jour
    # que dans ce qui reste ; puis les matières mêlées selon leur part du jour.
    ordre = []
    for r, m in enumerate(E.MATIERES):
        jamais = sorted((n for n in nouvelles if n["matiere"] == m), key=lambda n: (E.cle_sc(_sc_notion(n)), n["id"]))
        vues = par_date(n for n in anciennes if n["matiere"] == m)
        nv = len(vues) + sum(n["matiere"] == m for n in hier)
        file = sorted([((k + 0.5) / len(jamais), 0, k, n) for k, n in enumerate(jamais)]
                      + [((k + 0.5) / nv, 1, k, n) for k, n in enumerate(vues)], key=lambda x: x[:3])
        ordre += [((k + 0.5) / parts[m], r, n) for k, (*_, n) in enumerate(file)]
    ordre = [n for *_, n in sorted(ordre, key=lambda x: x[:2])] + hier
    # 25/12/2026 (demande de l'utilisateur) : cours mal compris révélé par un exercice, pas encore reposé : en premier.
    urgentes = {n["id"] for n in ordre if any(cours_rate_en_exercice(comp.get(i), debut) and derniere(i) >= vue[n["id"]]
                                              for i in groupes[n["id"]])}
    ordre.sort(key=lambda n: n["id"] not in urgentes)
    if (cible or regle.get("par_examen")) and not veille:
        nb = min(nb, len(ordre))          # la part du jour ne redonne pas ce qui a déjà été vu aujourd'hui
    ordre += ratees + par_date(n for n in notions if n["id"] in tenues)
    statuts = {n["id"]: s for s, ns in (("jamais vue", nouvelles), ("vue, pas encore tenue", anciennes), ("vue hier, pas tenue", hier),
                                        ("ratée aujourd'hui", ratees)) for n in ns}
    statuts.update({i: "à poser en premier : cours raté dans un exercice" for i in urgentes})
    avec_demo = {n["id"] for n in notions if n["matiere"] != "mesure"
                 and any(i in preuves or ctx["notions"][i].get("type") == "demonstration" for i in groupes[n["id"]])}
    choix = sorted(ordre[:nb], key=lambda n: (E.MATIERES.index(n["matiere"]), E.cle_sc(_sc_notion(n)), n["id"]))
    return {"notions": choix, "total": len(notions), "tenues": len(tenues), "reste": len(reste), "cible": cible, "taux": taux,
            "echeances": {m: (len(ns), E.fin_matiere(ctx["dispo"], m)) for m, ns in du_m.items() if ns} if regle.get("par_examen") else {},
            "faites": faites, "vues": sum(map(bool, vue.values())), "jamais": len(nouvelles), "groupes": groupes,
            "urgentes": [n["id"] for n in choix if n["id"] in urgentes],
            "demos": {n["id"] for n in choix} & avec_demo, "avec_demo": avec_demo, "ordre": ordre,
            "statuts": {n["id"]: statuts.get(n["id"], "tenue, à rafraîchir") for n in notions}}


def lignes_reprise_cours(ctx, plan) -> list[str]:
    q = reprise_cours(ctx, plan)
    if not q or not q["notions"]:
        return []
    L = [f"## Reprise du cours au programme ({len(q['notions'])} notions, dont {len(q['demos'])} avec démo)",
         f"Déjà travaillées avec Claude : {q['vues']}/{q['total']}, dont {q['tenues']} tenues sur preuve ; il en reste {q['reste']}"
         + (f", à tenir le {q['cible']}" if q["cible"] else "")
         + f" ({q['jamais']} jamais vues, {q['reste'] - q['jamais']} vues mais pas encore tenues ; même proportion dans la part du jour)"
         f". Réussite récente : {100 * q['taux']:.0f} % des notions posées, le nombre du jour en tient compte. Liste de départ : l'ordre et le compte à jour viennent de `tools/reprise.py suite`."]
    if q["echeances"]:
        L.append("- À tenir avant chaque examen : " + " ; ".join(f"{NOMS[m]} {k} d'ici le {f:%d/%m}" for m, (k, f) in
                                                                sorted(q["echeances"].items(), key=lambda x: x[1][1])))
    if q["urgentes"]:
        L.append("- **En premier**, cours raté dans un exercice : " + " ; ".join(f"`{i}`" for i in q["urgentes"]))
    for m in E.MATIERES:
        ns = [n for n in q["notions"] if n["matiere"] == m]
        if ns:
            L.append(f"- {NOMS[m]} : " + " ; ".join(f"`{n['id']}` {_court(n['titre'], 45)}"
                                                    + (f" (+{len(q['groupes'][n['id']]) - 1})" if len(q["groupes"][n["id"]]) > 1 else "")
                                                    + (" **(démo)**" if n["id"] in q["demos"] else "") for n in ns))
    return L


def points_du_jour(ctx, d, nb=3) -> list[dict]:
    """25/12/2026 (demande de l'utilisateur) : points de méthode ratés en exercice (state/points.yaml), encore ouverts, à
    poser à froid après le cours : ni créés ni essayés le jour même, jamais une matière déjà passée ; d'abord ceux vus il
    y a le plus longtemps, puis l'examen le plus proche. `nb` par jour prévus d'office : le cours reste la priorité (`points_sans_fin` s'il veut continuer)."""
    return [p for p in points_sans_fin(ctx, d) if p["statut"] == "ouvert" and _vu_point(p) < str(d)][:nb]


def _vu_point(p) -> str:
    return max([str(p["cree"])] + [str(x["date"]) for x in p.get("essais") or []])


def points_sans_fin(ctx, d) -> list[dict]:
    """25/12/2026 (demande de l'utilisateur : « à l'infini aussi », comme le cours) : tous les points de méthode, dans
    l'ordre où les poser, jamais à court. Les ouverts pas vus aujourd'hui, puis ceux notés aujourd'hui et pas encore
    essayés, puis ceux ratés aujourd'hui (sur un autre cas), puis les acquis et les justes du jour, à rafraîchir."""
    def rang(p):
        du_jour = [x for x in p.get("essais") or [] if str(x["date"]) == str(d)]
        if p["statut"] == "acquis" or (du_jour and du_jour[-1]["verdict"] == "juste"):
            return 3
        return 2 if du_jour else 1 if _vu_point(p) >= str(d) else 0
    return sorted((p for p in ctx.get("points") or [] if E.examen_matiere(ctx["dispo"], p["matiere"]) > d),
                  key=lambda p: (rang(p), _vu_point(p), len(p.get("essais") or []),
                                 E.examen_matiere(ctx["dispo"], p["matiere"]), p["id"]))


def lignes_points(ctx, plan) -> list[str]:
    pts = [] if plan["info"]["off"] else points_du_jour(ctx, plan["date"])
    return ["", f"## Après le cours : points de méthode de tes exercices ({len(pts)}, pas des questions de cours)"] + [
        f"- `{p['id']}` {p['point']} · raté dans `{p['exercice']}`{' ' + p['question'] if p.get('question') else ''}"
        for p in pts] if pts else []


# ------------------------------------------------------------------ Anki
def _requete(ids) -> str:
    return " or ".join(f'"Id:{i}"' for i in ids)


def recherche_sujet(notions, couverture, cartes) -> str:
    """Recherche Anki unique : anciennes notes (nid:...) + cartes de cours (\"Id:...\") des notions, sans les
    cartes d'exercices (réviser le cours seul)."""
    notions = set(notions)
    nids = sorted({int(n) for k in notions for n in ((couverture or {}).get(k) or {}).get("notes") or []})
    parts = ([f"nid:{','.join(map(str, nids))}"] if nids else [])
    parts += [f'"Id:{c["id"]}"' for c in cartes if c.get("notion") in notions and not est_carte_exercice(c)]
    return f"({' or '.join(parts)})" if parts else ""


def a_revoir_dus(entrees, d, faits=()) -> list[dict]:
    """Entrées de state/a_revoir.yaml à montrer au plan de `d` : `pour` échu, et pas encore consommées par
    une séance travaillée (un résultat enregistré un jour entre `pour` et `d`)."""
    faits = {str(f) for f in faits}
    return [e for e in entrees or [] if str(e.get("pour")) <= str(d)
            and not any(str(e.get("pour")) <= f < str(d) for f in faits)]


def recherche_a_revoir(entrees, d, faits=()) -> str:
    """Cartes existantes que le debrief a demandé de revoir (state/a_revoir.yaml, champ `pour`)."""
    du_jour = a_revoir_dus(entrees, d, faits)
    nids = sorted({int(e["nid"]) for e in du_jour if e.get("nid")})
    parts = ([f"nid:{','.join(map(str, nids))}"] if nids else [])
    parts += [f'"Id:{i}"' for i in dict.fromkeys(e["id"] for e in du_jour if e.get("id"))]
    return f"({' or '.join(parts)})" if parts else ""


def entrees_faibles(ctx) -> list[dict]:
    """Règle (b) : entrées du type `a_revoir` pour les cartes des notions faibles (`pour` = lendemain de `maj`) ;
    elles se consomment comme celles de a_revoir.yaml (a_revoir_dus)."""
    res = []
    cou = ctx.get("couverture") or {}
    for i, c in _comp(ctx).items():
        if not est_faible(c) or not c.get("maj"):
            continue
        pour = str(E.en_date(c["maj"]) + dt.timedelta(1))
        res += [{"pour": pour, "nid": int(n)} for n in (cou.get(i) or {}).get("notes") or []]
        res += [{"pour": pour, "id": k["id"]} for k in ctx["cartes"] if k.get("notion") == i]
    return res


def _sc_matiere(ctx, plan) -> list[str]:
    """Tous les sous-chapitres de la matière du bloc (exercices et notions), triés, dans la limite du cours."""
    m = plan["matiere"]
    tous = set(exercices_par_sc(plan["exos"], m))
    tous |= {f"{n.get('chapitre')} > {n['sous_chapitre']}" for n in ctx["notions"].values()
             if n.get("matiere") == m and n.get("sous_chapitre") and n.get("chapitre")}
    tous |= set(prerequis_par_sc(ctx, m))       # règle (d) : sous-chapitre d'un prérequis rattaché
    limite = (ctx.get("avancement") or {}).get(m)
    return sorted((s for s in tous if _dans_limite(s, limite)), key=E.cle_sc)


def sc_max_du_jour(plan):
    """Le sous-chapitre le plus avancé des exercices du bloc et de l'annale du jour, dans la matière du bloc."""
    scs = [e.get("sous_chapitre") for e, g in plan["items"]
           if g.split(" ")[0] in ("bloc", "annale") and e["matiere"] == plan["matiere"] and e.get("sous_chapitre")]
    return max(scs + [plan["sous_chapitre"]], key=E.cle_sc) if plan.get("sous_chapitre") else None


def notions_requises(ctx, plan) -> set[str]:
    """Notions qu'il faut avoir apprises avant les exercices du jour (demande du 11/11/2026 : jamais un exercice
    dont une notion préalable n'a pas été vue) : dans la matière du bloc, toutes les notions du poly et tous les
    prérequis rattachés (règle d) des sous-chapitres jusqu'au plus avancé des exercices du bloc ; plus les notions
    citées par les exercices du bloc et de l'annale, et leurs prérequis (`requis_par`)."""
    res = set()
    if plan.get("sous_chapitre"):
        m, fin = plan["matiere"], E.cle_sc(sc_max_du_jour(plan))
        scs = [s for s in _sc_matiere(ctx, plan) if E.cle_sc(s) <= fin]
        cles = {tuple(E.cle_sc(s)) for s in scs}
        res = {n["id"] for n in ctx["notions"].values()
               if n.get("matiere") == m and n.get("sous_chapitre") and tuple(E.cle_sc(_sc_notion(n))) in cles}
        rattaches = prerequis_par_sc(ctx, m)
        for s in scs:
            res |= set(prerequis_de(rattaches, s))
    # 04/12/2026 (relecture) : même sans bloc (jour d'annales), les notions citées par les exercices du jour comptent.
    # Tous les exercices du jour, reprises comprises (02/12/2026) : une reprise peut citer une notion jamais apprise.
    return res | notions_citees(ctx, plan)


def notions_citees(ctx, plan) -> set[str]:
    """Notions citées par les exercices du jour, et les prérequis qui les servent (`requis_par`)."""
    items = list(plan["items"])
    cites = {n for e, _ in items for n in e.get("notions") or []}
    ids = {e["id"] for e, _ in items} | cites
    return cites | {n["id"] for n in ctx["notions"].values() if est_prerequis(n) and ids & set(n.get("requis_par") or [])}


def notions_sans_exercice(ctx, plan) -> list[dict]:
    """Notions du poly des sous-chapitres sans aucun exercice situés entre le sous-chapitre du bloc et le plus
    avancé des exercices du jour (ex. 1.3.1 « Présentation du modèle » avant les exercices du 1.3.2) : jamais au
    « Cours » sinon. Celles déjà `tenue` ou `reliee` sont omises."""
    if not plan.get("sous_chapitre"):
        return []
    m = plan["matiere"]
    debut, fin = E.cle_sc(plan["sous_chapitre"]), E.cle_sc(sc_max_du_jour(plan))
    avec = {tuple(E.cle_sc(e.get("sous_chapitre"))) for e in ctx["exercices"] if e.get("matiere") == m}
    comp = _comp(ctx)
    res = [n for n in ctx["notions"].values()
           if n.get("matiere") == m and n.get("sous_chapitre") and not est_prerequis(n)
           and debut < E.cle_sc(_sc_notion(n)) <= fin and tuple(E.cle_sc(_sc_notion(n))) not in avec
           and (comp.get(n["id"]) or {}).get("niveau") not in ("tenue", "reliee")]
    return sorted(res, key=lambda n: (E.cle_sc(_sc_notion(n)), n["id"]))


def sc_suivants(ctx, plan) -> list[str]:
    """Sous-chapitres de la matière du bloc après celui du bloc."""
    return [s for s in _sc_matiere(ctx, plan) if E.cle_sc(s) > E.cle_sc(plan["sous_chapitre"])]


def sc_precedents(ctx, plan) -> list[str]:
    """Sous-chapitres de la matière du bloc avant celui du bloc."""
    return [s for s in _sc_matiere(ctx, plan) if E.cle_sc(s) < E.cle_sc(plan["sous_chapitre"])]


def jours_travailles(ctx) -> set[str]:
    """Dates (AAAA-MM-JJ) où au moins un résultat d'exercice est enregistré."""
    return {str(E.en_date(r["date"])) for r in ctx.get("resultats") or []}


def anciennes_notes(ctx, plan, client=None) -> list[int]:
    """Anciennes notes de l'utilisateur (couverture.yaml) des notions du sous-chapitre du bloc, au plus
    ANCIENNES_MAX, hors plafond `cartes_par_jour`. Le paquet L3 n'a aucune nouvelle carte par jour : sans
    cela, une ancienne carte jamais apprise ne sortirait plus.

    Avec Anki (`client`) : celles qui sont encore `is:new` dans Anki. Sans Anki : celles qui n'ont pas déjà
    été proposées un jour travaillé (state/anki_anciennes.yaml)."""
    if not plan["sous_chapitre"]:
        return []
    d = str(plan["date"])
    faits = jours_travailles(ctx)
    avant = set() if client else {int(n) for k, ns in (ctx.get("anciennes_donnees") or {}).items()
                                  if str(k) < d and str(k) in faits for n in ns}
    bloc = {e["id"] for e, g in plan["items"] if g == "bloc"}
    cou = ctx.get("couverture") or {}
    cand: list[int] = []
    for n in notions_sc(ctx, plan["exos"], plan["matiere"], plan["sous_chapitre"], bloc):
        for nid in (cou.get(n) or {}).get("notes") or []:
            if int(nid) not in avant and int(nid) not in cand:
                cand.append(int(nid))
    if client:
        nouveaux = client.nids_nouveaux(cand)
        cand = [n for n in cand if n in nouveaux]
    return cand[:ANCIENNES_MAX]


def ordre_cartes(ctx, plan, libres) -> list[dict]:
    """Cartes candidates dans l'ordre : erreurs et exercices, `a_revoir` dues, puis les sous-chapitres de la
    matière du bloc (passés, bloc, suivants), chacun selon la notion de la carte, prérequis L1-L2 d'abord."""
    d = str(plan["date"])
    ordre = [c for c in libres if TAGS_PRIORITAIRES & set(c.get("tags") or [])]
    # règle (b) : cartes nouvelles d'un prérequis L1-L2 `inconnue`, toutes matières, juste après les prioritaires,
    # s'il sert déjà : son sous-chapitre est atteint dans sa matière (18/11/2026 : un prérequis rattaché au
    # chapitre 5 attend le chapitre 5, il ne passe pas avant le chapitre 1 ; la règle (d) le sert à son tour).
    inconnus = {i for i, c in _comp(ctx).items() if c.get("niveau") == "inconnue"
                and est_prerequis(ctx["notions"].get(i)) and prerequis_atteint(plan, ctx["notions"][i])}
    ordre += [c for c in libres if c.get("notion") in inconnus]
    dues = {e["id"] for e in a_revoir_dus(ctx.get("a_revoir"), d, jours_travailles(ctx)) if e.get("id")}
    ordre += [c for c in libres if c["id"] in dues]
    if plan["sous_chapitre"]:
        # Progression linéaire : d'abord les cartes restantes des sous-chapitres déjà passés de la matière,
        # dans l'ordre du poly, puis le bloc, puis la suite.
        # Une carte suit le sous-chapitre de SA notion (notions.yaml), pas celui des exercices qui la citent :
        # sinon une notion du chapitre 2 citée par un exercice du 1.3 passerait avant le 1.4.
        m = plan["matiere"]
        rattaches = prerequis_par_sc(ctx, m)
        for sc in sc_precedents(ctx, plan) + [plan["sous_chapitre"]] + sc_suivants(ctx, plan):
            # Dans un sous-chapitre, les prérequis L1-L2 (règle (d) : y compris ceux d'une autre matière que
            # requiert un élément du sous-chapitre) passent avant le poly.
            prereq = set(prerequis_de(rattaches, sc))
            poly = {n["id"] for n in ctx["notions"].values()
                    if n.get("matiere") == m and _dans_sc(n, sc) and not est_prerequis(n)}
            ordre += [c for c in libres if c.get("notion") in prereq]
            ordre += cartes_poly_d_abord(ctx, libres, poly)
    # 04/12/2026 : quand la matière du bloc n'a plus de notion à apprendre (ou une matière n'a plus d'exercice,
    # donc plus de bloc), le quota continue sur les autres matières, dans l'ordre du cycle puis du poly : sinon
    # leurs notions ne seraient jamais servies et le cours ne serait pas fini avant `fin_cartes`.
    m0 = plan.get("matiere")
    debut = (E.CYCLE.index(m0) + 1) if m0 in E.CYCLE else 0
    for k in range(len(E.CYCLE)):
        m = E.CYCLE[(debut + k) % len(E.CYCLE)]
        if m == m0:
            continue
        rattaches = prerequis_par_sc(ctx, m)
        for sc in _sc_matiere(ctx, {**plan, "matiere": m}):
            prereq = set(prerequis_de(rattaches, sc))
            poly = {n["id"] for n in ctx["notions"].values()
                    if n.get("matiere") == m and _dans_sc(n, sc) and not est_prerequis(n)}
            ordre += [c for c in libres if c.get("notion") in prereq]
            ordre += cartes_poly_d_abord(ctx, libres, poly)
    return list({c["id"]: c for c in ordre}.values())


def est_uvsq(n) -> bool:
    """Notion tirée d'un cours UVSQ (source `uvsq/...`), fichée en attendant le poly de Paris Cité."""
    return "uvsq" in str(((n or {}).get("source") or {}).get("fichier") or "").lower()


def cartes_poly_d_abord(ctx, libres, ids) -> list[dict]:
    """Cartes des notions `ids` d'un sous-chapitre : celles du poly de Paris Cité d'abord, puis celles d'une
    notion UVSQ qui y est rattachée (09/12/2026 : le poly complet arrive, ses cartes passent en premier)."""
    uvsq = {i for i in ids if est_uvsq(ctx["notions"].get(i))}
    return [c for c in libres if c.get("notion") in ids - uvsq] + [c for c in libres if c.get("notion") in uvsq]


def est_carte_exercice(c) -> bool:
    """Carte d'exercice (tag `exercice`) : donnée à part des cartes de cours."""
    return "exercice" in (c.get("tags") or [])


def premier_don(ctx, d) -> dict[int, str]:
    """Premier jour (AAAA-MM-JJ, au plus `d`) où le plan a donné chaque ancienne note dans « à apprendre » :
    state/anki_anciennes.yaml et le journal des séances (state/seance.yaml, qui réunit les séances d'un jour)."""
    res: dict[int, str] = {}
    sources = list((ctx.get("anciennes_donnees") or {}).items())
    sources += [(k, (v or {}).get("anciennes")) for k, v in (ctx.get("seances") or {}).items()]
    for k, ns in sources:
        if str(k) <= str(d):
            for n in ns or []:
                if int(n) not in res or str(k) < res[int(n)]:
                    res[int(n)] = str(k)
    return res


def premieres_nouvelles(client, ids, n, donnees=None) -> list[str]:
    """Les `n` premiers de `ids` (dans l'ordre) que le client Anki dit encore à apprendre ; lecture par lots.
    Un id `nid:<n>` est une ancienne note (couverture.yaml), lue par `nids_a_apprendre` : hors ECG, déjà
    apprise dans Anki mais pas revue depuis que le plan l'a donnée, elle est encore à apprendre (18/11/2026).
    `donnees` : premier jour donné de chaque ancienne note (`premier_don`)."""
    res: list[str] = []
    for k in range(0, len(ids), LOT_ANKI):
        if len(res) >= n:
            break
        lot = ids[k:k + LOT_ANKI]
        cartes = [i for i in lot if not i.startswith("nid:")]
        nids = [int(i[4:]) for i in lot if i.startswith("nid:")]
        nouveaux = (client.ids_nouveaux(cartes) if cartes else set()) |                    ({f"nid:{x}" for x in client.nids_a_apprendre(nids, donnees)} if nids else set())
        res += [i for i in lot if i in nouveaux]
    return res[:n]


def cartes_anciennes(ctx, exclues=frozenset()) -> list[dict]:
    """Anciennes notes de couverture.yaml en pseudo-cartes `nid:<n>` rattachées à leur notion (17/11/2026) :
    elles suivent l'ordre du poly avec les cartes du système et comptent dans le même plafond, si bien qu'un
    chapitre est fini, anciennes notes comprises, avant le suivant."""
    res, vus = [], set(exclues)
    for n, e in (ctx.get("couverture") or {}).items():
        for nid in (e or {}).get("notes") or []:
            if int(nid) not in vus:
                vus.add(int(nid))
                res.append({"id": f"nid:{int(nid)}", "notion": n, "tags": []})
    return res


def fin_cartes(ctx, m=None) -> dt.date:
    """Date à laquelle toutes les cartes de cours doivent être apprises : `fin_cartes` de dispo.yaml, sinon une
    semaine avant la fin des révisions (la dernière semaine sert à réviser, pas à apprendre).
    `m` (12/12/2026) : `fin_cartes_par_matiere[m]` s'il existe (mesure, examinée une semaine plus tard)."""
    dispo = ctx["dispo"]
    propre = (dispo.get("fin_cartes_par_matiere") or {}).get(m)
    if propre:
        return E.en_date(propre)
    if dispo.get("fin_cartes"):
        return E.en_date(dispo["fin_cartes"])
    return E.fin_base(dispo) - dt.timedelta(JOURS_REVISION_CARTES)


def plafond_notions(ctx, d, restantes: int, par_matiere=None) -> dict:
    """Nombre de notions nouvelles du jour (règle du 23/11/2026 : on raisonne en notions, définitions et
    propriétés comprises, plus en cartes ; demande du 18/11/2026 : tout apprendre avant les examens) :
    `notions_par_jour` au moins, et assez pour finir les `restantes` notions d'ici `fin_cartes`, sur les jours
    de travail. Chaque notion choisie apporte TOUTES ses cartes encore à apprendre."""
    dispo = ctx["dispo"]
    base = dispo.get("notions_par_jour", NOTIONS_DEFAUT)
    fin = fin_cartes(ctx)
    jours = sum(1 for j in E.jours(E.en_date(d), fin) if E.jour_info(dispo, j)["minutes_exercices"] > 0)
    besoin = (math.ceil(restantes / jours) if jours else restantes) if restantes else 0
    if par_matiere:
        # 12/12/2026 : une échéance de cartes par matière ; chaque échéance D tient les notions des matières qui
        # finissent au plus tard à D (recalculé chaque jour, donc un jour pris par une autre matière se rattrape).
        fins = {m: fin_cartes(ctx, m) for m in par_matiere}
        besoins = []
        for D in sorted(set(fins.values())):
            n = sum(v for m, v in par_matiere.items() if fins[m] <= D)
            j = jours_travail(dispo, E.en_date(d), D)
            besoins.append((math.ceil(n / j) if j else n) if n else 0)
        besoin = max(besoins)
    return {"plafond": max(base, besoin), "restantes": restantes, "jours": jours, "fin": fin, "base": base}


def ids_a_apprendre(client, ids, donnees=None) -> set[str]:
    """Parmi ces cartes de cours (ids du système et `nid:` d'anciennes notes), celles encore à apprendre."""
    cartes = [i for i in ids if not i.startswith("nid:")]
    nids = [int(i[4:]) for i in ids if i.startswith("nid:")]
    return (client.ids_nouveaux(cartes) if cartes else set()) | \
        ({f"nid:{n}" for n in client.nids_a_apprendre(nids, donnees)} if nids else set())


def premieres_notions(ids, a_apprendre, notion_de, n, seules=frozenset(), neuves=None) -> list[str]:
    """Les cartes à apprendre des `n` premières unités (ordre de `ids`) : une unité est une notion, qui vient
    entière (toutes ses cartes, système et anciennes notes), sauf une carte de `seules` (erreur, `a_revoir`
    due), qui compte seule et n'entraîne pas sa notion. `neuves` (12/12/2026) : seule une notion qui a encore
    une carte jamais vue dans Anki prend une place du quota ; une notion dont les cartes sont toutes commencées
    (rouges ou orange, vues en avance) n'en prend pas, Anki les redonne seul."""
    neuves = a_apprendre if neuves is None else neuves
    def unite(i):
        return ("carte", i) if i in seules else ("notion", notion_de.get(i))
    choisies: list = []
    for i in ids:
        if i in a_apprendre and (i in neuves or i in seules) and unite(i) not in choisies and len(choisies) < n:
            choisies.append(unite(i))
    garde = set(choisies)
    return [i for i in ids if i in a_apprendre and unite(i) in garde]


def anki(ctx, plan, client=None) -> dict:
    """Cartes à apprendre et cartes déjà vues à réviser.

    Avec `client` (Anki répond) : une carte est vue si et seulement si elle n'est plus `is:new` dans Anki ;
    à apprendre = les N premières non vues dans l'ordre de `ordre_cartes`, sans réservation à l'avance.
    Sans client : estimation d'après state/anki_plan.yaml (cartes proposées un jour passé travaillé).
    Cartes de cours (plafond `cartes_par_jour` ; les anciennes notes s'y ajoutent hors plafond) et cartes
    d'exercices (tag `exercice`) à part, avec leur propre plafond `exercices_par_jour` (demande du 09/11/2026 :
    deux paquets filtrés, le cours du jour d'un côté, les exercices à revoir de l'autre)."""
    d = str(plan["date"])
    # Seuls les jours passés comptent : une entrée d'un jour futur vient d'un plan régénéré depuis, elle est caduque.
    # … et seulement les jours travaillés (un résultat enregistré) : les cartes d'un jour sauté reviennent.
    faits = jours_travailles(ctx)
    avant = {i for k, ids in ctx["anki_plan"].items() if str(k) < d and str(k) in faits for i in ids}
    notions_jour = notions_des_exercices(ctx, plan)
    exportees = ctx.get("exportees")
    if client:
        # une carte jamais exportée ne peut pas être apprise : on la signale au lieu de la proposer
        libres = [c for c in ctx["cartes"] if exportees is None or c["id"] in exportees] + cartes_anciennes(ctx)
    else:
        deja = {int(n) for k, ns in (ctx.get("anciennes_donnees") or {}).items()
                if str(k) < d and str(k) in faits for n in ns}
        libres = [c for c in ctx["cartes"] if c["id"] not in avant] + cartes_anciennes(ctx, deja)
    ordre = ordre_cartes(ctx, plan, libres)
    off = plan["info"]["off"] or bool(plan["info"].get("veille_jour"))     # 15/12/2026 : veille = pas de nouvelle carte
    # Règle du 23/11/2026 : on compte en NOTIONS (toutes leurs cartes), assez pour que toutes les notions de
    # cours encore à apprendre (toutes matières) le soient avant `fin_cartes`.
    cours = [c["id"] for c in libres if not est_carte_exercice(c)]
    notion_de = {c["id"]: c.get("notion") for c in libres}
    a_apprendre = ids_a_apprendre(client, cours, premier_don(ctx, d)) if client else set(cours)
    # Tag `hors_quota` (25/11/2026 : tableau des lois, revu d'un coup) : ces cartes ne comptent pas comme notions
    # nouvelles ; tant qu'elles ne sont pas apprises, elles s'ajoutent toutes, hors quota, sans plafond.
    hors = {c["id"] for c in libres if "hors_quota" in (c.get("tags") or [])}
    # 12/12/2026 : une carte déjà commencée dans Anki (vue en avance, encore rouge ou orange) n'est plus une
    # nouvelle : le quota et le reste à apprendre se comptent en notions qui ont une carte jamais vue.
    neufs = getattr(client, "ids_neufs", None) if client else None
    neuves = (neufs([i for i in a_apprendre if not i.startswith("nid:")]) |
              {i for i in a_apprendre if i.startswith("nid:")}) if neufs else a_apprendre
    lim = ctx.get("avancement") or {}
    # 16/12/2026 : cours en avance (`cartes_apres_fin`) : hors du quota à finir avant `fin_cartes`.
    differees = {i for i in cours if i not in hors and regle_en_avance(ctx, notion_de.get(i)) is not None}
    unites = {u for u in (notion_de[i] for i in neuves - hors - differees)  # 14/12/2026 : au-delà de la limite de cours, rien
              if not (ctx["notions"].get(u) or {}).get("sous_chapitre")
              or _dans_limite(_sc_notion(ctx["notions"][u]), lim.get(ctx["notions"][u].get("matiere")))}
    par_m = collections.Counter((ctx["notions"].get(u) or {}).get("matiere") for u in unites)
    plafond = plafond_notions(ctx, plan["date"], len(unites), par_m)
    limite = 0 if off else plafond["plafond"]
    limite_exos = 0 if off else ctx["dispo"].get("exercices_par_jour", EXERCICES_DEFAUT)
    ids_tous = [c["id"] for c in ordre if not est_carte_exercice(c)]
    ids_exos = [c["id"] for c in ordre if est_carte_exercice(c)]
    requis = set() if off else notions_requises(ctx, plan)
    # Une notion en avance n'est requise que si un exercice du jour la cite (pas parce qu'elle précède le bloc).
    citees = notions_citees(ctx, plan)
    requis = {u for u in requis if regle_en_avance(ctx, u) is None or u in citees}
    seules = {c["id"] for c in libres if TAGS_PRIORITAIRES & set(c.get("tags") or [])} | \
        {e["id"] for e in a_revoir_dus(ctx.get("a_revoir"), d, faits) if e.get("id")}
    ids = [i for i in ids_tous if i not in hors and (i not in differees or i in seules)]
    nouvelles = premieres_notions(ids, a_apprendre, notion_de, limite, seules, neuves)
    # Notions dont les exercices du jour ont besoin et pas encore apprises : toutes, sans plafond (23/11/2026).
    deja = set(nouvelles)
    requises = [i for i in ids + [i for i in cours if i not in set(ids) and i not in hors]
                if i in a_apprendre and i not in deja and notion_de.get(i) in requis]
    # 02/12/2026 (annale pro-par2425-ex03 : 15 notions du poly de modélisation apprises, aucune de celles de
    # l'annale) : celles qui dépassent le quota y comptent quand même ; on retire autant de notions prises
    # seulement pour suivre l'ordre du poly (les dernières), jamais une notion requise ni une carte « seule ».
    n_requises = len({notion_de.get(i) for i in requises if i in neuves and i not in differees})
    if n_requises:
        libres_poly = [u for u in dict.fromkeys(notion_de.get(i) for i in nouvelles if i not in seules)
                       if u not in requis and not est_prerequis(ctx["notions"].get(u))]
        retirees = set(libres_poly[max(0, len(libres_poly) - n_requises):])
        nouvelles = [i for i in nouvelles if i in seules or notion_de.get(i) not in retirees]
    # 14/12/2026 (demande de l'utilisateur : finir le cours de modélisation à sa prochaine séance) : un jour dont le
    # bloc est d'une matière de `cartes_d_un_coup`, toutes ses cartes de cours encore à apprendre s'ajoutent, sans
    # plafond ; le quota des jours suivants se recalcule sur ce qui reste.
    # 15/12/2026 (« prochaine séance proba ou modélisation, je finis les deux en même temps ») : le bloc d'une de ces
    # matières apporte les cartes de TOUTES les matières de la liste, jamais au-delà de la limite de cours.
    m_coup = plan.get("matiere")
    liste = ctx["dispo"].get("cartes_d_un_coup") or []
    if not off and m_coup and m_coup in liste:
        deja = set(nouvelles) | set(requises)

        def du_coup(i):
            n = ctx["notions"].get(notion_de.get(i)) or {}
            return n.get("matiere") in liste and (not n.get("sous_chapitre") or _dans_limite(
                _sc_notion(n), lim.get(n.get("matiere"))))
        nouvelles += [i for i in ids if i in a_apprendre and i not in deja and du_coup(i)]
    # 16/12/2026 : cours en avance, de `debut` à `fin` : les notions restantes réparties sur les jours de travail
    # (après `fin`, ce qui reste se répartit jusqu'au dernier jour planifiable).
    avance, avance_infos = [], []
    for k, r in enumerate(ctx["dispo"].get("cartes_apres_fin") or []):
        debut, fin = E.en_date(r["debut"]), E.en_date(r["fin"])
        if ctx["dispo"].get("bonus_vitaux") and not plan.get("programme_fini"):
            continue          # 23/12/2026 : aucune carte hors programme tant que le programme n'est pas vu
        if off or plan["date"] < debut or not jour_avant_examen(ctx["dispo"], plan["date"], r["matiere"]):
            continue
        deja = set(nouvelles) | set(requises)
        ids_r = [i for i in cartes_en_avance(ctx, k, libres) if i not in hors and i not in deja]
        restantes = list(dict.fromkeys(notion_de[i] for i in ids_r if i in neuves))
        jusqu = fin if plan["date"] <= fin else E.fin_globale(ctx["dispo"])
        jours = max(1, sum(jour_avant_examen(ctx["dispo"], j, r["matiere"]) for j in E.jours(plan["date"], jusqu)))
        par_jour = r.get("cartes_par_jour")
        if par_jour:      # 22/12/2026 : rythme fixe, notions entières, total le plus proche ; rien après `fin`
            if plan["date"] > fin:
                continue
            tailles = collections.Counter(notion_de[i] for i in ids_r if i in neuves)
            choisies, total = set(), 0
            for u in restantes:
                if choisies and total + tailles[u] - par_jour >= par_jour - total:
                    break
                choisies.add(u)
                total += tailles[u]
        else:
            choisies = set(restantes[:math.ceil(len(restantes) / jours)])
        avance += [i for i in ids_r if notion_de[i] in choisies and i in a_apprendre]
        if choisies:
            avance_infos.append({"matiere": r["matiere"], "des": r["des"], "notions": len(choisies),
                                 "restantes": len(restantes), "fin": fin, "par_jour": par_jour})
    d_abord = [i for i in nouvelles + requises if i not in seules and notion_de.get(i) in requis]
    revues = [] if off else [i for i in ids_tous + [i for i in cours if i not in set(ids_tous)]
                             if i in hors and i in a_apprendre]
    if client:
        exercices = premieres_nouvelles(client, ids_exos, limite_exos)
        liees = [c["id"] for c in libres if c.get("notion") in notions_jour]
        encore = client.ids_nouveaux(liees) if liees else set()
        revoir = [i for i in liees if i not in encore]
    else:
        exercices = ids_exos[:limite_exos]
        revoir = [c["id"] for c in ctx["cartes"] if c["id"] in avant and c.get("notion") in notions_jour]
    choisis = nouvelles + requises
    plafond["notions_jour"] = len({notion_de.get(i) for i in nouvelles if i not in seules and i not in set(d_abord)})
    plafond["notions_requises"] = len({notion_de.get(i) for i in d_abord})
    plafond["cartes_revues"] = len(revues)
    requises = requises + revues             # même traitement en aval (recherche Anki, anki_plan)
    anciennes = [int(i[4:]) for i in choisis if i.startswith("nid:")]
    nouvelles = [i for i in nouvelles if not i.startswith("nid:")]
    requises = [i for i in requises if not i.startswith("nid:")]
    return {
        "nouvelles": nouvelles,
        "requises": requises,          # hors quota, sans plafond : les exercices du jour en ont besoin (23/11/2026)
        "d_abord": [i for i in d_abord if not i.startswith("nid:")],  # 02/12/2026 : à apprendre en premier
        "exercices": exercices,
        "anciennes": anciennes,       # anciennes notes choisies dans la même file, dans le plafond
        "avance": [i for i in avance if not i.startswith("nid:")],               # 16/12/2026 : cours en avance
        "avance_anciennes": [int(i[4:]) for i in avance if i.startswith("nid:")],
        "avance_infos": avance_infos,
        "jamais_vues": [i for i in choisis + avance if i in neuves],      # 26/12/2026 : bleues, absentes des paquets du jour
        "revoir": revoir,
        "plafond": plafond,           # en notions : {plafond, restantes, jours, fin, base, notions_jour, notions_requises}
        "source": "anki" if client else "estimee",
        "non_exportees": 0 if exportees is None else sum(c["id"] not in exportees for c in ctx["cartes"]),
    }


def _ecrire(chemin, donnees, entete=""):
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(entete)
        yaml.safe_dump(donnees, f, allow_unicode=True, sort_keys=False, width=200)


def cartes_proposees(cartes) -> list[str]:
    """Toutes les cartes du système proposées par ce plan (journal `anki_plan.yaml` et `seance.yaml`)."""
    return cartes["nouvelles"] + (cartes.get("requises") or []) + (cartes.get("avance") or []) + (cartes.get("exercices") or [])


def anciennes_proposees(cartes) -> list[int]:
    return cartes["anciennes"] + (cartes.get("avance_anciennes") or [])


def enregistrer_anki(racine, ctx, d, ids):
    """Mémorise les cartes données ce jour dans state/anki_plan.yaml (une carte n'est donnée qu'une fois)."""
    ap = {str(k): v for k, v in ctx["anki_plan"].items() if str(k) < str(d)}     # les jours futurs sont caducs
    if ids:
        ap[str(d)] = ids
    else:
        ap.pop(str(d), None)
    _ecrire(Path(racine) / "state" / "anki_plan.yaml", dict(sorted(ap.items())))


def enregistrer_anciennes(racine, ctx, d, nids):
    """Mémorise les anciennes notes données ce jour dans state/anki_anciennes.yaml."""
    ap = {str(k): v for k, v in (ctx.get("anciennes_donnees") or {}).items() if str(k) < str(d)}
    if nids:
        ap[str(d)] = nids
    else:
        ap.pop(str(d), None)
    _ecrire(Path(racine) / "state" / "anki_anciennes.yaml", dict(sorted(ap.items())),
            "# Anciennes notes (nid) données dans « à apprendre », par jour (lu par tools/plan.py).\n")


def enregistrer_bloc(racine, ctx, plan):
    """Mémorise le bloc planifié dans state/blocs.yaml ({date: {matiere, sous_chapitre}})."""
    blocs = {str(k): v for k, v in (ctx.get("blocs") or {}).items()}
    if plan["matiere"]:
        blocs[str(plan["date"])] = {"matiere": plan["matiere"], "sous_chapitre": plan["sous_chapitre"]}
    else:
        blocs.pop(str(plan["date"]), None)
    _ecrire(Path(racine) / "state" / "blocs.yaml", dict(sorted(blocs.items())),
            "# Blocs planifiés par tools/plan.py : {AAAA-MM-JJ: {matiere, sous_chapitre}}.\n"
            "# La rotation des matières part du dernier bloc effectivement travaillé (résultat ce jour-là).\n")


# ------------------------------------------------------------------ échéance
def dans_objectif(e, ctx=None) -> bool:
    """Objectif de l'échéance (choix du 10/11/2026) : annales de Paris Cité, vital et important, plus les
    exercices d'intuition (15/12/2026, quelle que soit leur importance). Secondaire et exotique passent
    après, s'il reste du temps."""
    return (bool(e.get("annale_prioritaire")) or E.categorie(e) in ("vital", "important")
            or (ctx is not None and e["id"] in intuition_ids(ctx)))


def rythme(ctx, d: dt.date, exos, etats, resultats=None) -> dict:
    """Où en est l'objectif « chaque exercice de l'objectif réussi seul une fois » (état acquis ou maîtrisé).

    - charge : minutes au moins pour y arriver, si chaque exercice passe à sa prochaine tentative
      (jamais tenté : `temps_min` ; à revoir : le temps de sa reprise, partielle si des questions sont justes) ;
    - requis : exercices à faire passer acquis par semaine, sur les jours de travail restants, pour l'échéance la
      plus exigeante (`requis_fin`, `requis_matieres`, `requis_reste`, `jours`) ;
    - perdus : exercices restants d'une matière qui n'a plus aucun jour de travail (hors du requis) ;
    - observe : exercices passés acquis sur les 7 derniers jours ; tentatives et réussites seul sur 7 jours ;
    - fin_projetee : date à ce rythme (None si aucun acquis sur 7 jours) ;
    - minutes_jour : minutes d'exercices par jour de travail pour tenir la charge."""
    resultats = ctx["resultats"] if resultats is None else resultats
    objectif = [e for e in exos if dans_objectif(e, ctx) and dans_perimetre(ctx, e)]
    reste = [e for e in objectif if etats[e["id"]]["etat"] not in E.ACQUIS]
    qmap = E.questions(resultats, d)
    nb_reste = len(reste)
    dispo = ctx["dispo"]
    # Échéances par matière (12/12/2026) : un groupe par échéance D (matières qui finissent au plus tard à D, jours
    # de travail jusqu'à D). La projection est celle du groupe le plus en retard. 22/12/2026 : le requis est le plus
    # élevé des groupes ; avant, sans exercice sur 7 jours, il se réduisait à la première échéance (la topologie).
    fins = {m: E.fin_matiere(dispo, m) for m in E.MATIERES}
    reste = [e for e in reste if fins.get(e["matiere"], d) >= d]
    charge = sum(reprise_partielle(e, qmap.get(e["id"]))["temps_min"] if etats[e["id"]]["etat"] == "a_revoir"
                 else e["temps_min"] for e in reste)
    groupes = []
    for D in sorted({fins.get(e["matiere"], E.fin_base(dispo)) for e in reste} or {E.fin_base(dispo)}):
        rs = [e for e in reste if fins.get(e["matiere"], d) <= D]
        groupes.append((D, rs, jours_travail(dispo, d, D, {e["matiere"] for e in rs})))
    D = cible_programme(dispo, d)      # 23/12/2026 : échéance commune du programme, hors examens blancs
    if D:
        bl = {e["id"] for es in examens_blancs(ctx, exos, True).values() for e in es} \
            if dispo.get("examens_blancs_dates") else set()
        groupes.insert(0, (D, [e for e in reste if e["id"] not in bl], jours_travail(dispo, d, D)))
    avant = _etats(objectif, resultats, d - dt.timedelta(8), premier_passage(ctx))
    hier = _etats(objectif, resultats, d - dt.timedelta(1), premier_passage(ctx))
    observe = sum(1 for e in objectif if hier[e["id"]]["etat"] in E.ACQUIS and avant[e["id"]]["etat"] not in E.ACQUIS)
    recents = [r for r in resultats if d - dt.timedelta(7) <= E.en_date(r["date"]) < d]

    def projection(rs):
        return d + dt.timedelta(math.ceil(len(rs) * 7 / observe)) if observe and rs else None

    def retard(g):
        return (projection(g[1]) - g[0]) if g[1] else dt.timedelta.min

    # sans rythme observé, aucune projection à comparer : la dernière échéance, qui couvre toutes les matières
    fin, rs, _ = max(groupes, key=retard) if observe else groupes[-1]
    perdus = max((r for _, r, j in groupes if not j), key=len, default=[])
    tenables = [(D, len(r) - len(perdus), j, r) for D, r, j in groupes if j]
    r_fin, r_reste, jours, r_exos = max(tenables, key=lambda g: (g[1] / g[2], g[0]), default=(fin, 0, 0, []))

    def matieres(exos):
        return [m for m in E.MATIERES if any(e["matiere"] == m for e in exos)]

    def mins(rs):
        return sum(reprise_partielle(e, qmap.get(e["id"]))["temps_min"] if etats[e["id"]]["etat"] == "a_revoir"
                   else e["temps_min"] for e in rs)
    return {"objectif": len(objectif), "acquis": len(objectif) - nb_reste, "reste": len(reste), "charge": charge,
            "faits": sum(s["etat"] != "jamais" for s in etats.values()),
            "jours": jours, "fin": fin, "requis": math.ceil(r_reste * 7 / jours) if jours else None,
            "requis_fin": r_fin, "requis_reste": r_reste, "perdus": perdus, "matieres_reste": matieres(reste),
            "requis_matieres": [m for m in matieres(r_exos) if m not in matieres(perdus)], "fin_matieres": matieres(rs),
            "observe": observe, "tentatives": len(recents),
            "seuls": sum(1 for r in recents if r["resultat"] == "reussi"),
            "fin_projetee": projection(rs),
            "minutes_jour": max((math.ceil(mins(r) / j) for _, r, j in groupes if j), default=None)}


def lignes_rythme(r, capacite: int, premier=False) -> list[str]:
    fait = "vus une première fois" if premier else "réussis seul une fois"
    hors = r["faits"] - r["acquis"] if premier else 0          # 24/12/2026 : sinon le compte semble oublier des exercices faits
    L = [f"- Objectif (annales, vital, important {fait}) : {r['acquis']}/{r['objectif']} exercices"
         + (f" (plus {hors} faits hors programme, {r['faits']} en tout)" if hors > 0 else "") + " ; "
         f"au moins {r['charge']} min pour {capacite} min de capacité."]
    if not r["reste"]:
        return L + ["- Rythme : objectif atteint."]
    if not r["jours"]:
        return L + ["- Rythme : **plus aucun jour de travail avant l'échéance**."]
    L.append(f"- Rythme : il faut {r['requis']} exercices {'vus pour la première fois' if premier else 'réussis seul'} par semaine, environ {math.ceil(r['requis_reste'] / r['jours'])} par jour de travail "
             f"({r['requis_reste']} exercices, {', '.join(r['requis_matieres'])}, d'ici le {r['requis_fin']} : {r['jours']} jours de travail "
             f"restants) ; 7 derniers jours : {r['observe']}, pour {r['tentatives']} tentatives dont {r['seuls']} "
             f"réussies seul.")
    if r["perdus"]:
        L.append(f"- **ALERTE** : plus aucun jour de travail pour {len(r['perdus'])} exercices ("
                 + ", ".join(m for m in E.MATIERES if any(e["matiere"] == m for e in r["perdus"])) + ").")
    de = "" if r["fin_matieres"] == r["matieres_reste"] else " (" + ", ".join(r["fin_matieres"]) + ")"
    if r["fin_projetee"] is None:
        L.append(f"- Projection : **aucun exercice {'vu' if premier else 'réussi seul'} sur 7 jours : à ce rythme, pas fini le {r['fin']}{de}**.")
    elif r["fin_projetee"] > r["fin"]:
        L.append(f"- Projection : **fin le {r['fin_projetee']}, après le {r['fin']}{de}**.")
    else:
        L.append(f"- Projection : fin le {r['fin_projetee']} (échéance {r['fin']}{de}).")
    if r["charge"] > capacite:
        L.append(f"- **ALERTE** : la charge dépasse la capacité. Il faudrait {r['minutes_jour']} min d'exercices "
                 "par jour, ou réduire l'objectif.")
    return L


def echeance(ctx, plan) -> list[str]:
    """Minutes restantes (annales + vital + important non maîtrisés), par matière, contre la capacité."""
    b = plan["bilan"]
    pp = premier_passage(ctx)
    lignes = lignes_rythme(rythme(ctx, plan["date"], plan["exos"], plan["etats"]), b["capacite"], pp)
    lignes += [("- Premier passage restant (exercices jamais vus ; les reprises sont gérées par l'utilisateur) : " if pp else
                "- Jusqu'à la maîtrise (2 réussites espacées, chaque exercice compté une fois) : ") + f"{b['total']} min ; "
               f"capacité jusqu'au {b['fin']} : {b['capacite']} min ; marge : {b['marge']} min."]
    if b.get("besoin_jour"):
        lignes.append(f"- Temps d'exercices calibré : au moins {b['besoin_jour']} min par jour de travail (charge restante "
                      "/ jours restants), recalculé à chaque séance : un jour faible relève les suivants.")
    if b.get("besoin_brut", 0) > b.get("besoin_jour", 0):
        lignes.append(f"- **ALERTE** : il faudrait {b['besoin_brut']} min par jour, au-dessus du plafond "
                      f"`minutes_exercices_max` ({b['besoin_jour']} min) : ajouter du temps ou réduire l'objectif.")
    if ctx["dispo"].get("annales_a_la_fin"):
        lignes.append("- Annales : " + ("**ouvertes**, tous les vitaux et importants sont "
                                        + ("vus." if pp else "réussis seul.")
                                        if plan.get("phase_annales") else
                                        "après tous les vitaux et importants " + ("vus une fois" if pp else "réussis seul")
                                        + (" (matières d'échéance au plus tard le " + str(E.fin_base(ctx["dispo"]))
                                           + ")." if ctx["dispo"].get("fin_par_matiere") else " (toutes matières).")))
    part = b["capacite"] * PART_CAPACITE
    for m in E.MATIERES:
        v = b["par"][m]
        tot = sum(v.values())
        ligne = (f"- {m} : {tot} min (annales {v['annales']}, vital {v['vital']}, important {v['important']}"
                 + (f", intuition {v['intuition']}" if v.get("intuition") else "") + ")")
        if tot > part:
            ligne += f" — **dépasse sa part ({round(part)} min)**"
        lignes.append(ligne)
    bonus = bonus_restants(ctx, plan["exos"], plan["etats"], plan["date"])
    if bonus:
        der = [e for e in bonus if e["id"] in set(ctx["dispo"].get("en_dernier") or [])]
        if der:
            lignes.append(f"- En dernier, s'il reste du temps (les moins utiles pour les annales, hors charge) : {len(der)} exercices, "
                          f"{sum(e['temps_min'] for e in der)} min.")
        bonus = bonus[len(der):]
        lignes.append(f"- Bonus (vitaux hors programme, après tout le reste, hors charge) : {len(bonus)} exercices, "
                      f"{sum(e['temps_min'] for e in bonus)} min.")
    if b["marge"] < 0:
        lignes.append(f"- **ALERTE** : il manque {-b['marge']} min. Réduire le périmètre ou ajouter du temps.")
    propres = ctx["dispo"].get("fin_par_matiere") or {}
    if propres:
        autres = [m for m in E.MATIERES if m not in propres]
        lignes.append("- Échéances : " + " ; ".join(f"{m} le {E.fin_matiere(ctx['dispo'], m)}" for m in propres)
                      + (f" ; {', '.join(autres)} le {E.fin_base(ctx['dispo'])}" if autres else "") + ".")
    par_m = ctx["dispo"].get("examens_par_matiere") or {}
    doute = ctx["dispo"].get("examens_a_confirmer")
    if par_m or doute:
        noms = [f"{m} le {v}" for m, v in par_m.items()]
        if doute or any(m not in par_m for m in E.MATIERES):
            noms.append(f"autres : semaine du {ctx['dispo']['examens']} (à confirmer)")
        lignes.append("- Examens : " + " ; ".join(noms) + ".")
    if ctx["dispo"].get("examens_blancs_dates"):     # 15/12/2026
        bl = examens_blancs(ctx, plan["exos"], True)
        lignes.append(f"- Examens blancs (de J-{BLANC_DEBUT} à J-{BLANC_FIN} de l'examen, un par jour au plus) : "
                      + " ; ".join(f"{m} dès le {premier_jour_blanc(ctx['dispo'], m)}"
                                   for m in E.MATIERES if m in bl)
                      + ("" if all(m in bl for m in E.MATIERES) else " ; aucun pour "
                         + ", ".join(m for m in E.MATIERES if m not in bl) + " (pas d'annale de Paris Cité au programme)") + ".")
    return lignes


# ------------------------------------------------------------------ rendu
def _source(e) -> str:
    s = next((s for s in e.get("sources") or [] if s.get("fichier")), None)
    if s:
        # 25/12/2026 : PDF d'énoncé absent de ce PC (`bibliotheque/` n'est pas versionnée) : les corrigés de Paris Cité
        # reprennent l'énoncé, on renvoie donc au corrigé officiel plutôt qu'à un lien mort.
        c = e.get("corrige") or {}
        ref = c.get("ref") if isinstance(c.get("ref"), dict) else {}
        biblio = E.RACINE / "bibliotheque"
        if (c.get("statut") == "officiel" and ref.get("fichier") and not (biblio / s["fichier"]).exists()
                and (biblio / ref["fichier"]).exists()):
            return f"énoncé dans le corrigé ({s.get('numero')} ; {s['fichier']} absent de ce PC)"
        return f"{s['fichier']} p.{s.get('page')} ({s.get('numero')})"
    s = (e.get("sources") or [{}])[0]
    return f"{s.get('etab', '?')} : {s.get('numero', '?')}"


def _corrige(e) -> str:
    """23/12/2026 : où lire le corrigé, seul en cas de blocage ; un corrigé rédigé par Claude (`verifie`) est signalé."""
    c = e.get("corrige") or {}
    r = c.get("ref") if isinstance(c.get("ref"), dict) else {}
    if not r.get("fichier"):
        return ""
    return (f" · corrigé : {r['fichier']}" + (f" p.{r['page']}" if r.get("page") else "")
            + (" (par Claude, à confirmer)" if c.get("statut") == "verifie" else ""))


def _ref(n) -> str:
    """Où lire la notion : le PDF et la page, sinon « prérequis L1-L2 » (pas de poly)."""
    s = n.get("source") or {}
    if s.get("fichier"):
        return f"{s['fichier']} p.{s['page']}" if s.get("page") else s["fichier"]
    return "prérequis L1-L2" if est_prerequis(n) else "sans source"


PAQUETS_ANKI = {"topologie": "Topologie", "mesure": "Mesure et intégration", "modelisation": "Modélisation",
                "proba": "Probabilités 5"}      # = anki.MATIERES (anki.py importe genanki : pas d'import ici)


def paquet_anki(m) -> str:
    """Paquet Anki d'une matière (`deck:` inclut ses sous-paquets `::Cours` et `::Exercices`)."""
    return f"tg::Maths::L3 Paris Cité::{PAQUETS_ANKI[m]}"


def _court(txt, n=60) -> str:
    return txt if len(txt) <= n else txt[: n - 1] + "…"


def a_consolider(ctx, plan) -> list[str]:
    """Règle (a) : lignes de la section « À consolider » (liste vide s'il n'y a rien)."""
    comp, m = _comp(ctx), plan.get("matiere")
    if not comp or not m or not plan.get("sous_chapitre"):
        return []
    cles = [E.cle_sc(s) for s in sc_precedents(ctx, plan) + [plan["sous_chapitre"]]]
    attaches = {i for k, ids in prerequis_par_sc(ctx, m).items() if E.cle_sc(k) in cles for i in ids}
    choisies = []
    for i, c in comp.items():
        n = ctx["notions"].get(i)
        if not n or not est_a_consolider(c):
            continue
        dans = n.get("matiere") == m and E.cle_sc(_sc_notion(n)) in cles
        inconnu_rattache = est_prerequis(n) and c.get("niveau") == "inconnue" and i in attaches
        if dans or inconnu_rattache:
            choisies.append((i, n, c))
    choisies.sort(key=lambda t: (not _ouvertes(t[2]), NIVEAUX.index(t[2]["niveau"]) if t[2].get("niveau") in NIVEAUX else 9,
                                 E.cle_sc(_sc_notion(t[1])), t[0]))
    return _lignes_consolider(choisies)


def _lignes_consolider(choisies) -> list[str]:
    """Mise en forme de la section « À consolider » : A_CONSOLIDER_MAX lignes puis « + k autres »."""
    lignes = []
    for i, n, c in choisies[:A_CONSOLIDER_MAX]:
        ouv = _ouvertes(c)
        dire = (max(ouv, key=lambda x: str(x.get("date")))["texte"] if ouv else c.get("vision")) or ""
        morceaux = [f"`{i}` {_court(n['titre'], 50)}", c.get("niveau") + (f" (via `{c['via']}`)" if c.get("via") else ""),
                    " ".join(str(dire).split()), _ref(n)]
        lignes.append(_court("- " + " · ".join(x for x in morceaux if x), 160))
    if len(choisies) > A_CONSOLIDER_MAX:
        lignes.append(f"- + {len(choisies) - A_CONSOLIDER_MAX} autres")
    return lignes


def a_consolider_matiere(ctx, m) -> list[str]:
    """Veille d'examen (15/12/2026) : notions « À consolider » de la matière `m`, dans la limite du cours, les plus
    faibles d'abord (même ordre que `a_consolider`)."""
    lim = (ctx.get("avancement") or {}).get(m)
    choisies = []
    for i, c in _comp(ctx).items():
        n = ctx["notions"].get(i)
        if n and n.get("matiere") == m and est_a_consolider(c) \
                and (not n.get("sous_chapitre") or _dans_limite(_sc_notion(n), lim)):
            choisies.append((i, n, c))
    choisies.sort(key=lambda t: (not _ouvertes(t[2]), NIVEAUX.index(t[2]["niveau"]) if t[2].get("niveau") in NIVEAUX else 9,
                                 E.cle_sc(_sc_notion(t[1])), t[0]))
    return _lignes_consolider(choisies)


def lignes_veille(ctx, plan) -> list[str]:
    """Section « Veille d'examen » de NOW.md (règle du 15/12/2026) : aucun exercice nouveau ; relire les erreurs et
    les méthodes ; notions à consolider et recherche Anki (cours et exercices) des matières concernées."""
    ms = [m for m in E.MATIERES if m in (plan["info"].get("veille") or [])]
    if not ms:
        return []
    L = ["## Veille d'examen : " + " ; ".join(f"{NOMS[m]} (examen le {E.examen_matiere(ctx['dispo'], m)})" for m in ms),
         "- Aucun exercice nouveau. Relis tes erreurs (cartes d'erreurs, coquilles et points d'attention de tes cartes "
         "d'exercices) et les méthodes (" + ", ".join(f"`matieres/{m}/methodes.yaml`" for m in ms) + ")."]
    for m in ms:
        cons = a_consolider_matiere(ctx, m)
        L += [f"- À consolider, {NOMS[m].lower()} :"] + [("  " + x) for x in cons] if cons else \
            [f"- À consolider, {NOMS[m].lower()} : rien."]
    for m in ms:
        L.append(f"- Anki, {NOMS[m].lower()} (cours et exercices ; paquet filtré, « replanifier » décoché) : "
                 f"`\"deck:{paquet_anki(m)}\" -is:suspended`")
    return L


def reprises_en_plus(ctx, plan) -> list[dict]:
    """Option `--toutes-reprises` (demande du 11/11/2026) : tous les exercices `a_revoir` qui ne sont pas déjà dans
    le plan, dus ou non, hors budget, en reprise partielle (seulement les questions manquées). Ordre : date de
    reprise prévue, puis ordre du fichier."""
    d, etats = plan["date"], plan["etats"]
    deja = {e["id"] for e, _ in plan["items"]} | {e["id"] for e in plan.get("anki_seul") or []}
    qmap, pmap = E.questions(ctx["resultats"], d), E.points(ctx["resultats"], d)
    es = [e for e in plan["exos"] if etats[e["id"]]["etat"] == "a_revoir" and e["id"] not in deja]
    es.sort(key=lambda e: (str(etats[e["id"]]["du"]), e["ordre"]))
    return [reprise_partielle(e, qmap.get(e["id"]), pmap.get(e["id"])) for e in es]


def lignes_anki(ctx, cartes=None) -> list[str]:
    """26/12/2026 (`dispo.paquets_du_jour`, demandes de l'utilisateur : ne plus trier à la main, temps fixé par jour) : Anki en trois
    lignes, sans recherche à copier, sauf pour des cartes de cours jamais vues, que les paquets du jour ne prennent pas."""
    j = ctx["dispo"].get("journee") or {}
    L = ["", f"## Anki{f' ({j['anki']} min)' if j.get('anki') else ''}" + ("" if (cartes or {}).get("jamais_vues") else " : rien à copier"),
         "- « Vertes du jour » (cartes en apprentissage comprises), refait seul chaque jour. Dans l'ordre des numéros (l'examen le "
         "plus proche d'abord), « Après les examens » en dernier. Les démos se font pendant le cours.",
         "- « Exercices du jour », par matière puis bleus, à revoir, verts, plus tard : pour tes reprises, en plus de ce temps."]
    if ids := (cartes or {}).get("jamais_vues"):
        nids = [i[4:] for i in ids if i.startswith("nid:")]
        req = " or ".join(([_requete([i for i in ids if not i.startswith("nid:")])] if len(nids) < len(ids) else [])
                          + ([f"nid:{','.join(nids)}"] if nids else []))
        L += [f"- En plus, {len(ids)} cartes de cours jamais vues, à apprendre (paquet filtré, “replanifier” **coché**) :",
              "```", f"({req}) is:new -is:suspended", "```"]
    if (cartes or {}).get("source") == "estimee":
        L.append("Anki fermé : cartes estimées.")
    if (cartes or {}).get("non_exportees"):
        L.append(f"{cartes['non_exportees']} cartes pas encore exportées vers Anki (`python tools/anki.py`).")
    return L


def rediger(ctx, plan, cartes) -> list[str]:
    d, info = plan["date"], plan["info"]
    paquets = ctx["dispo"].get("paquets_du_jour")
    a_reviser = lignes_anki(ctx) if paquets else ["", "## Anki — à réviser", "- Toutes les cartes dues : `is:due`"]
    if info.get("examen_jour") and not info.get("fixe"):          # 17/12/2026 : rien de nouveau
        noms = " ; ".join(NOMS[m].lower() for m in info["examen_jour"])
        if info.get("minutes_revision"):     # 22/12/2026 : un autre examen le lendemain
            return [f"# NOW — {JOURS[d.weekday()]} {d} (jour d'examen : {noms})", "",
                    f"Après l'examen : {heures(info['minutes_revision'])} de révision pour celui de demain, rien de nouveau.",
                    ""] + lignes_veille(ctx, plan) + [""] + lignes_reprise_cours(ctx, plan) + a_reviser
        return [f"# NOW — {JOURS[d.weekday()]} {d} (jour d'examen : {noms})", "", "Jour d'examen : rien de nouveau."] + a_reviser
    nature = info["raison"] if info["off"] or info.get("fixe") else ("veille d'examen" if info.get("veille_jour")
                                                 else "quota" if info["quota"] else "normal")
    if plan.get("seance"):
        nature = info["raison"] or nature
        L = [f"# NOW — séance {JOURS[d.weekday()]} {d}{' ' + plan['heure'] if plan.get('heure') else ''} ({nature})", ""]
    else:
        L = [f"# NOW — {JOURS[d.weekday()]} {d} ({nature})", ""]
    if info["off"]:
        L.append("Aucun exercice aujourd'hui.")
    elif info.get("veille_jour"):          # 15/12/2026 : veille de toutes les matières encore actives
        L += ["Aucun exercice nouveau aujourd'hui.", ""] + lignes_veille(ctx, plan) + [""] + lignes_reprise_cours(ctx, plan)
    else:
        if plan["matiere"]:
            x, y = plan["vitaux"]
            mot = "vus" if premier_passage(ctx) else "acquis"
            L.append(f"Bloc du jour : {NOMS[plan['matiere']]} — {plan['sous_chapitre']} (vitaux {mot} {x}/{y})")
        elif plan.get("phase_annales"):
            L.append("Bloc du jour : annales (tous les vitaux et importants sont vus)")
        else:
            L.append("Bloc du jour : aucun (rien à planifier)")
        dj = plan.get("dernier_jour")
        L.append(f"Dernier jour travaillé : {dj} ({JOURS[dj.weekday()]})" if dj else "Dernier jour travaillé : aucun")
        if jt := journee_type(ctx["dispo"], d):
            L.append(jt)
        L += ["", f"## Exercices ({plan['minutes']}/{info['minutes_exercices']} min)"]
        # Ordre de travail : annale, bloc, puis les reprises en fin de séance (seul, sur papier ; demande du 08/11/2026).
        # Le choix des exercices ne change pas : les reprises dues restent réservées en premier dans le temps.
        affiches = plan["items"] + [(e, "plus") for e in plan.get("en_plus") or []]
        comp = f"Complément : {NOMS.get(plan.get('complement'), plan.get('complement'))}, après le bloc"
        bl = plan.get("blanc")
        titre_blanc = (f"Examen blanc {NOMS[bl['matiere']].lower()} {bl['annee']}"
                       + (" (examen + partiel, dans le programme)" if bl.get("complete") else "")
                       + f" : en conditions réelles, {heures(bl['duree'])} chronométrées, sans notes ni corrigé "
                       f"(examen le {bl['examen']})") if bl else ""
        for titre, genre in (("Intuition (après la base, avant l'examen blanc ; comprendre, pas s'entraîner)", "intuition"),
                             ("Examen blanc", "blanc"), ("Application hors limite de cours (vitaux, hors annales)", "application"),
                             ("Annale", "annale"), ("Bloc", "bloc"), (comp, "complément"),
                             ("Annales, après le bloc (il termine les vitaux et importants)", "suite"),
                             ("Bonus : d'abord les exercices laissés en dernier, puis les vitaux hors programme", "bonus"),
                             ("Reprises (en fin de séance)", "reprise"),
                             ("Reprises en plus : toutes les autres à revoir, hors budget, à la toute fin", "plus")):
            groupe = [(e, g) for e, g in affiches if g.split(" ")[0] == genre]
            if not groupe:
                continue
            if genre == "blanc":
                L += [f"### {titre_blanc} ({sum(e['temps_min'] for e, _ in groupe)} min estimées)",
                      "Ensuite, la copie est corrigée en séance : « regarde » ou Opus high (docs/PLAN.md)."]
            else:
                L.append(f"### {titre} ({sum(e['temps_min'] for e, _ in groupe)} min)")
            for e, g in groupe:
                etiquette = g.replace("suite", "annale") if genre in ("annale", "suite") else ""
                ligne = f"- [ ] `{e['id']}` {etiquette + ' · ' if etiquette else ''}{_court(e['titre'])} · {e['temps_min']} min · {_source(e)}{'' if genre == 'blanc' else _corrige(e)}"
                if e.get("a_refaire"):
                    pts = e.get("points") or {}
                    reste = " ; ".join(RESTE_LISIBLE.get(q, q) + (f" ({pts[q]})" if pts.get(q) else "")
                                       for q in e["a_refaire"])
                    justes = e["questions_justes"]
                    ligne += (f" · **seulement {reste}**" if justes else f" · **à refaire : {reste}**")
                    if justes:
                        ligne += f" ({', '.join(justes)} déjà juste{'s' if len(justes) > 1 else ''})"
                if e.get("enonce") is None:
                    ligne += " · **énoncé à extraire**"
                if genre == "intuition":
                    ligne += " · intuition : " + _court(intuition_ids(ctx).get(e["id"], {}).get("raison", ""), 110)
                L.append(ligne)
        if not plan["items"]:
            L.append("- (rien à planifier)")
        seul = plan.get("anki_seul") or []
        if seul:
            L.append(f"### Reprises seul dans Anki (hors séance, sans Claude : dis juste ce que tu as réussi ou raté)")
            for e in seul:
                ligne = f"- [ ] `{e['id']}` {_court(e['titre'])} · {_source(e)}"
                if e.get("a_refaire"):
                    ligne += " · seulement " + ", ".join(RESTE_LISIBLE.get(q, q) for q in e["a_refaire"])
                L.append(ligne)
        # 12/11/2026 : paquet filtré de TOUTES les cartes d'exercices réussis ou presque ; Anki décide quand les revoir
        ids_seul = {i for i, st in plan["etats"].items() if st.get("dernier") and st["dernier"][1] in SEUL}
        ce = [k["id"] for k in ctx["cartes"] if k.get("exercice") in ids_seul and "exercice" in (k.get("tags") or [])]
        if ce and not paquets:
            L += [f"Paquet filtré « Exercices seul » ({len(ce)} cartes d'exercices réussis ou presque ; "
                  "“replanifier” **coché** : Anki décide quand les revoir) :", "```", f"({_requete(ce)}) (is:due or is:new)", "```"]
        if info.get("veille"):                   # veille d'une matière seulement : les autres travaillent
            L += [""] + lignes_veille(ctx, plan)
        consolider = a_consolider(ctx, plan)
        if consolider:
            L += ["", "## À consolider"] + consolider
        notions = cours_du_jour(ctx, plan)
        sans_exo = notions_sans_exercice(ctx, plan)
        sujet = {n["id"] for n in notions} | notions_des_exercices(ctx, plan) | {n["id"] for n in sans_exo}
        questions = lignes_reprise_cours(ctx, plan)       # 23/12/2026 : à la place du cours de 30 min
        if questions:
            L += [""] + questions
            notions_affichees, sans_exo = [], []
        else:
            L += ["", f"## Cours ({info['minutes_cours']} min)"]
            notions_affichees = notions
        comp = _comp(ctx)
        for n in notions_affichees:
            c = comp.get(n["id"]) or {}
            deja = (f" · déjà vu : {c.get('niveau')}" + (f" (via `{c['via']}`)" if c.get("via") else "")) if c else ""
            L.append(f"- `{n['id']}` {_court(n['titre'], 50)}{deja} · {_ref(n)}")
        if not notions and not questions:
            L.append("- (aucune notion liée)")
        if sans_exo:
            L.append(_court("- Avant les exercices qui suivent, à voir aussi (sous-chapitre sans exercice) : "
                            + " ; ".join(f"`{n['id']}` {_court(n['titre'], 35)}" for n in sans_exo[:4])
                            + (f" ; + {len(sans_exo) - 4}" if len(sans_exo) > 4 else ""), 300))
        L += lignes_points(ctx, plan)
        if paquets:
            return L + lignes_anki(ctx, cartes) + ["", "## Échéance"] + echeance(ctx, plan)
        rech = recherche_sujet(sujet, ctx.get("couverture"), ctx["cartes"])
        L += ["", "## Anki — tout le sujet du jour"]
        L += ["```", rech, "```"] if rech else ["- (aucune carte pour ces notions)"]
        L.append("Outils → Créer un paquet filtré, coller, décocher “replanifier les cartes selon mes réponses” "
                 "pour réviser sans perturber le planning Anki.")
    if paquets:
        return L + lignes_anki(ctx, cartes) + ["", "## Échéance"] + echeance(ctx, plan)
    anciennes = cartes.get("anciennes") or []
    req = cartes.get("requises") or []
    nrev = (cartes.get("plafond") or {}).get("cartes_revues", 0)
    d_abord = cartes.get("d_abord") or []
    if d_abord:
        # 02/12/2026 : paquet filtré à part, à apprendre AVANT le reste et avant les exercices du jour.
        L += ["", f"## Anki — d'abord : le cours des exercices du jour ({len(d_abord)} cartes)",
              "```", f"(({_requete(d_abord)}) (is:new or (is:learn -is:review))) -is:suspended", "```"]
    apprendre = [i for i in cartes["nouvelles"] + req if i not in set(d_abord)]
    L += ["", f"## Anki — cours, à apprendre ensuite ({len(apprendre)} cartes"
              + (f", dont {nrev} hors quota à revoir d'un coup (tag `hors_quota`)" if nrev else "")
              + (f" + {len(anciennes)} anciennes" if anciennes else "") + ")"]
    p = cartes.get("plafond")
    if p:
        L.append((f"Notions du jour : {p['notions_requises']} pour les exercices du jour d'abord, puis "
                  if p.get("notions_requises") else "Notions du jour : ")
                 + f"{p.get('notions_jour', 0)} dans l'ordre du poly, sur un quota de {p['plafond']}"
                 + " (chaque notion avec toutes ses cartes). "
                 # 25/12/2026 : échéance passée, « d'ici le …, sur 0 jours » ne veut plus rien dire
                 + ("Cours au programme : toutes les notions ont été données." if not p["restantes"] else
                    f"Il reste {p['restantes']} notions de cours à apprendre (toutes matières)"
                    + (f" d'ici le {p['fin']}, sur {p['jours']} jours de travail" if p["jours"] else
                       f", échéance du {p['fin']} passée")
                    + (f" (minimum `notions_par_jour` : {p['base']})." if p["plafond"] == p["base"] else ".")))
    # Cartes du système : jamais une carte déjà apprise (en apprentissage : pas encore apprise). Anciennes notes :
    # sans filtre d'état, car une note hors ECG déjà apprise dans Anki se réapprend (règle du 18/11/2026).
    requete = " or ".join(([f"(({_requete(apprendre)}) (is:new or (is:learn -is:review)))"] if apprendre else [])
                          + ([f"nid:{','.join(map(str, anciennes))}"] if anciennes else []))
    requete = f"({requete}) -is:suspended" if requete else ""
    L += ["```", requete, "```"] if requete else ["- (aucune)"]
    if anciennes:
        L.append("Paquet filtré “replanifier” **coché** : une ancienne carte déjà apprise ne compte réapprise "
                 "qu'une fois revue (journal d'Anki).")
    exos = cartes.get("exercices") or []
    infos = cartes.get("avance_infos") or []
    if infos:        # 16/12/2026 : cartes_apres_fin
        ids_av, nids_av = cartes.get("avance") or [], cartes.get("avance_anciennes") or []
        req_av = " or ".join(([f"(({_requete(ids_av)}) (is:new or (is:learn -is:review)))"] if ids_av else [])
                             + ([f"nid:{','.join(map(str, nids_av))}"] if nids_av else []))
        L += ["", f"## Cours en avance (hors examen) — {sum(x['notions'] for x in infos)} notions",
              " ; ".join(f"{NOMS[x['matiere']]} dès le {x['des'].split(' - ')[0].lower()} : {x['notions']} notions sur "
                         f"{x['restantes']} restantes, " + (f"environ {x['par_jour']} cartes par jour " if x.get("par_jour")
                                                            else "") + f"jusqu'au {x['fin']}" for x in infos) + ".",
              "```", f"({req_av}) -is:suspended", "```"]
    L += ["", f"## Anki — exercices à revoir ({len(exos)} cartes)"]
    L += ["```", f"({_requete(exos)}) (is:new or (is:learn -is:review)) -is:suspended", "```",
          "Paquet filtré à part : cherche l'attaque avant de retourner la carte."] if exos else ["- (aucune)"]
    if plan.get("en_plus"):
        ar = {e["id"] for e, g in plan["items"] if g == "reprise"} | {e["id"] for e in plan["en_plus"]}
        ce = [k["id"] for k in ctx["cartes"] if k.get("exercice") in ar and "exercice" in (k.get("tags") or [])]
        L += ["", f"## Anki — cartes de toutes les reprises ({len(ce)}, apprises ou non)"]
        L += ["```", _requete(ce), "```", "À regarder après avoir refait l'exercice sur papier."] if ce else ["- (aucune)"]
    if cartes.get("source") == "estimee":
        L.append("Anki fermé : cartes estimées.")
    if cartes.get("non_exportees"):
        L.append(f"{cartes['non_exportees']} cartes pas encore exportées vers Anki (`python tools/anki.py`).")
    L += ["", "## Anki — à réviser", "- Toutes les cartes dues : `is:due`"]
    if cartes["revoir"]:
        L.append(f"- Déjà données, liées aux exercices du jour ({len(cartes['revoir'])}) : `{_requete(cartes['revoir'])}`")
    rech = recherche_a_revoir(list(ctx.get("a_revoir") or []) + entrees_faibles(ctx), plan["date"], jours_travailles(ctx))
    if rech:
        L += ["- Cartes existantes à revoir, signalées au debrief (paquet filtré, “replanifier” **coché**) :",
              "```", rech, "```"]
    faits = {r["exercice"] for r in ctx["resultats"]}
    ce_faits = [c["id"] for c in ctx["cartes"] if est_carte_exercice(c) and c.get("exercice") in faits]
    if ce_faits:
        L += [f"- Tous les exercices faits depuis le début, réussis ou non ({len(faits)} faits, {len(ce_faits)} avec "
              "carte ; paquet filtré, ordre « Ordre d'ajout », “replanifier” décoché) :", "```", _requete(ce_faits), "```"]
    L += ["", "## Échéance"] + echeance(ctx, plan)
    return L


def jour(date: dt.date, racine=E.RACINE, ecrire: bool = True) -> list[str]:
    """Calcule le plan du jour. `ecrire` : écrit NOW.md et mémorise les cartes Anki données et le bloc
    (la ligne de commande ne le fait qu'avec --ecrire : une simulation ne touche à rien)."""
    racine = Path(racine)
    ctx = contexte(racine)
    plan = plan_jour(ctx, date)
    cartes = anki(ctx, plan)
    cartes["source"] = "simulation"
    lignes = rediger(ctx, plan, cartes)
    if not ecrire:
        return lignes
    enregistrer_anki(racine, ctx, date, cartes_proposees(cartes))
    enregistrer_anciennes(racine, ctx, date, anciennes_proposees(cartes))
    enregistrer_bloc(racine, ctx, plan)
    (racine / "NOW.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    return lignes


def client_anki():
    """Client AnkiConnect (lecture seule) si Anki répond vite, sinon None. Aucun import ni appel en test."""
    try:
        import anki_connect as AC
    except ImportError:         # genanki absent : pas de lecture d'Anki
        return None
    c = AC.ClientAnki()
    return c if c.disponible() else None


def enregistrer_seance(racine, ctx, plan, cartes, maintenant):
    """Journal de la séance dans state/seance.yaml : ce qui a été proposé et la marge de départ.
    Une 2e séance le même jour complète la 1re (le bilan compare au total proposé)."""
    d = str(plan["date"])
    donnees = {str(k): v for k, v in (ctx.get("seances") or {}).items()}
    avant = donnees.get(d) or {}

    def union(a, b):
        return list(dict.fromkeys(list(a or []) + list(b or [])))

    b = plan["bilan"]
    donnees[d] = {
        "heure": avant.get("heure") or maintenant.strftime("%H:%M"),
        "exercices": union(avant.get("exercices"), [e["id"] for e, _ in plan["items"]]),
        "cartes": union(avant.get("cartes"), cartes_proposees(cartes)),
        "anciennes": union(avant.get("anciennes"), anciennes_proposees(cartes)),
        "anki": bool(cartes["source"] == "anki" or avant.get("anki")),
        "marge_debut": avant.get("marge_debut", b["marge"]),
        "restant_debut": avant.get("restant_debut", b["total"]),
    }
    _ecrire(Path(racine) / "state" / "seance.yaml", dict(sorted(donnees.items())),
            "# Journal des séances lancées par `plan.py seance` : ce qui a été proposé (lu par `plan.py bilan`).\n")


def nb_lignes(lignes) -> int:
    """Longueur de NOW.md pour la limite de MAX_LIGNES : la recherche de tous les exercices faits (4 lignes,
    à copier dans Anki, demandée par l'utilisateur le 01/12/2026) n'y compte pas."""
    return len(lignes) - (4 if any(l.startswith("- Tous les exercices faits") for l in lignes) else 0)


def seance(racine=E.RACINE, maintenant=None, client=None, toutes_reprises=False) -> list[str]:
    """Plan de la séance qui commence maintenant, d'après l'état réel : écrit NOW.md, mémorise le bloc, les
    cartes proposées (journal) et la séance. `client` : lecteur d'Anki (None : cartes estimées)."""
    racine = Path(racine)
    maintenant = maintenant or dt.datetime.now()
    d = maintenant.date()
    ctx = contexte(racine)
    plan = plan_jour(ctx, d, seance=True)
    plan["heure"] = maintenant.strftime("%H:%M")
    if toutes_reprises:
        plan["en_plus"] = reprises_en_plus(ctx, plan)
    cartes = anki(ctx, plan, client)
    lignes = rediger(ctx, plan, cartes)
    enregistrer_anki(racine, ctx, d, cartes_proposees(cartes))
    enregistrer_anciennes(racine, ctx, d, anciennes_proposees(cartes))
    enregistrer_bloc(racine, ctx, plan)
    enregistrer_seance(racine, ctx, plan, cartes, maintenant)
    (racine / "NOW.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    return lignes


def bilan_seance(ctx, d: dt.date, client=None) -> list[str]:
    """Bilan réel de la séance du jour `d`, calculé d'après les résultats enregistrés, le journal de séance
    et (si Anki répond) l'état des cartes. À recopier tel quel dans journal/<date>.md."""
    entree = (ctx.get("seances") or {}).get(str(d)) or {}
    # Une séance finie un autre jour (exercices faits le lendemain, résultats datés de ce jour-là) : on compte
    # tous les résultats enregistrés de `d` jusqu'à la séance suivante exclue (règle du 06/12/2026).
    suivantes = [E.en_date(k) for k in (ctx.get("seances") or {}) if E.en_date(k) > d]
    borne = min(suivantes) if suivantes else None
    resultats = [r for r in ctx["resultats"]
                 if E.en_date(r["date"]) >= d and (borne is None or E.en_date(r["date"]) < borne)]
    jusqu = max([E.en_date(r["date"]) for r in resultats] + [d])
    faits = {r["exercice"]: r for r in resultats}
    prevus = list(entree.get("exercices") or [])
    ok = [i for i in prevus if i in faits]
    non = [i for i in prevus if i not in faits]
    hors = [i for i in faits if i not in prevus]
    niveau = lambda i: f"{faits[i]['resultat']} (aide {faits[i].get('palier_aide', 0)})"  # noqa: E731
    L = ["## Bilan réel", ""]
    if not entree:
        L.append(f"- Aucune séance enregistrée le {d} par `plan.py seance` : exercices prévus inconnus.")
    L.append(f"- Exercices : {len(prevus)} prévus, {len(ok)} faits, {len(non)} non faits"
             + (f", {len(hors)} hors plan" if hors else "") + ".")
    for i in ok:
        L.append(f"  - fait : `{i}` · {niveau(i)}")
    vus = {r["exercice"] for r in ctx["resultats"] if E.en_date(r["date"]) <= jusqu}
    for i in non:
        if premier_passage(ctx) and i in vus:     # règle du 04/12/2026 : le plan ne reprend plus un exercice déjà vu
            L.append(f"  - non fait : `{i}` · déjà vu avant, le plan ne le reprend plus (reprise à ta charge)")
        else:
            L.append(f"  - non fait : `{i}` · reporté automatiquement (il revient au prochain plan)")
    for i in hors:
        L.append(f"  - hors plan : `{i}` · {niveau(i)}")
    cartes, anciennes = list(entree.get("cartes") or []), list(entree.get("anciennes") or [])
    if not cartes and not anciennes:
        L.append("- Cartes : aucune proposée.")
    elif client:
        try:
            encore = client.ids_nouveaux(cartes) if cartes else set()
            encore_a = client.nids_a_apprendre(anciennes, premier_don(ctx, d)) if anciennes else set()
            ap = [i for i in cartes if i not in encore]
            aa = [n for n in anciennes if n not in encore_a]
            L.append(f"- Cartes apprises dans la séance (lu dans Anki) : {len(ap)} sur {len(cartes)} proposées"
                     + (f", et {len(aa)} anciennes sur {len(anciennes)}" if anciennes else "") + ".")
            if encore:
                L.append(f"  - pas encore apprises : {', '.join(f'`{i}`' for i in cartes if i in encore)}"
                         " (elles reviennent au prochain plan)")
        except Exception as ex:          # Anki a cessé de répondre
            L.append(f"- Cartes : {len(cartes)} + {len(anciennes)} anciennes proposées ; Anki illisible ({ex}).")
    else:
        L.append(f"- Cartes : {len(cartes)} + {len(anciennes)} anciennes proposées ; Anki fermé, apprises non relevées.")
    exos = [e for e in ctx["exercices"] if E.planifiable(e)]
    demain = jusqu + dt.timedelta(1)
    b = bilan(ctx, demain, exos, _etats(exos, ctx["resultats"], jusqu, premier_passage(ctx)))
    debut = entree.get("marge_debut")
    L.append(f"- Marge recalculée : {b['marge']} min (restant {b['total']} min, capacité {b['capacite']} min du {demain} "
             f"au {b['fin']})" + (f" ; au début de la séance : {debut} min." if debut is not None else "."))
    L += lignes_rythme(rythme(ctx, demain, exos, _etats(exos, ctx["resultats"], demain, premier_passage(ctx))), b["capacite"],
                       premier_passage(ctx))
    if b["marge"] < 0:
        L.append(f"  - **ALERTE** : il manque {-b['marge']} min (" + ("ajouter du temps, voir `minutes_exercices_max`" if ctx["dispo"].get("annales_a_la_fin")
                                                    else "les annales s'ouvrent plus tôt")
                 + " ; on coupe d'abord l'exotique, puis le secondaire, jamais une annale).")
    return L


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    sp = p.add_subparsers(dest="cmd", required=True)
    j = sp.add_parser("jour", help="simule le plan d'une date (affiche, n'écrit rien sans --ecrire)")
    j.add_argument("--ecrire", action="store_true", help="écrit NOW.md et state/ (remplace le plan de la séance)")
    j.add_argument("--date", default=None, help="AAAA-MM-JJ (défaut : aujourd'hui)")
    j.add_argument("--racine", default=None, help="racine du dépôt (défaut : celui de l'outil)")
    sc_ = sp.add_parser("seance", help="écrit NOW.md pour la séance qui commence maintenant")
    sc_.add_argument("--racine", default=None)
    sc_.add_argument("--sans-anki", action="store_true", help="ne pas lire Anki (cartes estimées)")
    sc_.add_argument("--toutes-reprises", action="store_true",
                     help="ajoute en fin de séance tous les autres exercices à revoir, hors budget")
    b = sp.add_parser("bilan", help="bilan réel de la séance du jour (à recopier dans le journal)")
    b.add_argument("--date", default=None, help="AAAA-MM-JJ (défaut : aujourd'hui)")
    b.add_argument("--racine", default=None)
    b.add_argument("--sans-anki", action="store_true")
    a = p.parse_args()
    racine = Path(a.racine).resolve() if a.racine else E.RACINE
    if a.cmd == "seance":
        client = None if a.sans_anki else client_anki()
        lignes = seance(racine, client=client, toutes_reprises=a.toutes_reprises)
        print(f"NOW.md écrit pour la séance ({len(lignes)} lignes ; Anki {'lu' if client else 'fermé : cartes estimées'}).")
        if nb_lignes(lignes) > MAX_LIGNES and not a.toutes_reprises:
            # 14/12/2026 : simple avertissement, NOW.md est bien écrit (le code 1 faisait croire à un échec)
            print(f"ATTENTION : plus de {MAX_LIGNES} lignes (NOW.md est écrit quand même).", file=sys.stderr)
        return
    if a.cmd == "bilan":
        d = E.en_date(a.date) if a.date else dt.date.today()
        print("\n".join(bilan_seance(contexte(racine), d, None if a.sans_anki else client_anki())))
        return
    d = E.en_date(a.date) if a.date else dt.date.today()
    lignes = jour(d, racine, ecrire=a.ecrire)
    print(f"NOW.md écrit pour le {d} ({len(lignes)} lignes)." if a.ecrire
          else "\n".join(lignes) + "\n[simulation] rien n'a été écrit")
    if nb_lignes(lignes) > MAX_LIGNES:
        print(f"ATTENTION : plus de {MAX_LIGNES} lignes.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
