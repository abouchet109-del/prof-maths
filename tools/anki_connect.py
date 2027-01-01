"""Pilote Anki par AnkiConnect (http://127.0.0.1:8765, version 6) ; bibliothèque standard seulement.

Usage (depuis la racine du projet, Anki ouvert avec AnkiConnect pour tout sauf --dry-run) :
    python tools/anki_connect.py importer PAQUET.apkg [PAQUET.apkg ...]
    python tools/anki_connect.py fusionner [--dry-run] [--prerequis]
    python tools/anki_connect.py ranger [--dry-run]
    python tools/anki_connect.py annuler anki/export/fusion-AAAA-MM-JJ.csv
    python tools/anki_connect.py transferer [--dry-run]
    python tools/anki_connect.py vertes
    python tools/anki_connect.py installer-module

`vertes` (26/12/2026) : lit les paquets du jour (« Vertes du jour », « Exercices du jour »)
et dit s'ils sont à jour. Ils sont refaits une fois par jour par le module Anki `anki/module_vertes/`, pas par ce script : AnkiConnect ne
sait pas créer un paquet filtré. `installer-module` copie ce module dans Anki ; relancer Anki ensuite.

`transferer` (09/12/2026, tri des doublons UVSQ / Paris Cité, journal `state/tri_uvsq_*.yaml`) : pour chaque
carte UVSQ de verdict `doublon` pas encore traitée, recopie son état sur la carte du poly qui dit la même chose,
si celle-ci est encore neuve et la carte UVSQ en révision, puis suspend la carte UVSQ. AnkiConnect refuse
d'écrire type, queue, due et left (« protected state ») : la carte du poly passe en révision par `setDueDate`
à la même échéance, puis ivl, reps, lapses et factor sont recopiés. Une carte UVSQ encore en apprentissage
n'est pas recopiable sans inventer des réponses : la carte du poly reste neuve (pour le plan, les deux sont
« pas apprises »). Jamais de suppression : l'historique de révisions (revlog) reste sur la
carte UVSQ. Une carte du poly pas encore importée met la paire en attente. Le journal note ce qui a été fait et
l'état d'avant de la carte du poly. Les paquets ECG ne sont jamais touchés (seules les cartes du système, par
leur champ Id, sont lues ou modifiées).

`ranger` (09/11/2026) met les cartes posées directement dans un paquet de chapitre L3 dans son sous-paquet
`::Cours` (les exercices sont déjà dans `::Exercices`), pour réviser le cours seul. Le sous-paquet reprend
les options du chapitre. Les cartes dans un paquet filtré sont laissées (relancer après l'avoir vidé).
Même fichier d'annulation que `fusionner` (`anki/export/ranger-AAAA-MM-JJ.csv`), même commande `annuler`.

`fusionner` range les notes des paquets `tg::Maths::AoutLicenceMath::*` dans le paquet L3, selon les
chapitres de Paris Cité. Changer une carte de paquet garde son historique de révision. Aucun paquet n'est
supprimé, même vide. Avant toute modification, un fichier d'annulation (carte ; ancien paquet ; nouveau
paquet) est écrit dans `anki/export/` ; `annuler` remet chaque carte dans son ancien paquet.

Rattachement d'une note (fonction pure `cible`) :
  - ses notions sont celles de `matieres/*/couverture.yaml` qui la citent ; leur chapitre est celui de
    `notions.yaml`, donc le même que celui des cartes de cours ;
  - on garde les notions de la matière de l'ancien paquet (TH mesure -> mesure, Topologie -> topologie) ;
    plusieurs chapitres : le premier dans l'ordre du poly ;
  - une note d'un paquet TD rattachable va dans le sous-paquet `::Exercices` du chapitre ;
  - sinon, `inventaire/anki/rattachement_ancien.yaml` (rangement par lot des notes absentes de la couverture,
    d'après leur recto) : `nid: chapitre`, ou `nid: {chapitre: ..., exercices: true}` pour un paquet TD ;
  - sinon (valeur `null` : hors de tous les chapitres de la matière) :
    `tg::Maths::L3 Paris Cité::<Matière>::Autres (AoutLicenceMath)`.

`--prerequis` (fonction pure `cible_fusion`) : traite aussi les notes citées dans `couverture.yaml` par une
notion `type: prerequis`, quel que soit leur paquet source (Mathématiques DD centrale, AoutLicenceMath d'une
autre matière…) : elles vont dans le paquet du chapitre du prérequis, sauf si la couverture les rattache déjà
à un chapitre de la matière de leur ancien paquet AoutLicenceMath. Une note des paquets ECG
(`tg::Maths::1ere année`, `tg::Maths::2ere année ECG`) ne bouge jamais.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import html
import importlib.util
import json
import os
import re
import shutil
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import anki as A  # noqa: E402
import etat as E  # noqa: E402
import yaml  # noqa: E402  (déjà requis par etat)

RACINE = E.RACINE
URL = "http://127.0.0.1:8765"
VERSION = 6
PREFIXE = "tg::Maths::AoutLicenceMath"
ETIQUETTE = "AoutLicenceMath"
AUTRES = "Autres (AoutLicenceMath)"
MATIERE_ANCIEN = {"TH mesure": "mesure", "Topologie": "topologie"}   # 2e segment après le préfixe
# Référentiel de l'utilisateur : jamais déplacé. Le paquet de 2e année s'appelle « 2ere année ECG » dans Anki
# (vérifié le 18/11/2026) ; l'ancien nom documenté est gardé par prudence.
ECG = ("tg::Maths::1ere année", "tg::Maths::2ere année ECG", "tg::Maths::Cours deuxième année")
EN_TETE = ["carte", "ancien", "nouveau"]
RATTACHEMENT = Path("inventaire") / "anki" / "rattachement_ancien.yaml"


# ------------------------------------------------------------------ AnkiConnect
# 12/11/2026 : une carte vue une fois puis « À revoir » reste en apprentissage (is:learn) : pas encore apprise.
PAS_APPRISE = "(is:new or (is:learn -is:review)) -is:suspended"   # suspendue : écartée (tri du 17/11/2026)


class ErreurAnki(Exception):
    """AnkiConnect injoignable ou en erreur (la ligne de commande la transforme en message d'arrêt)."""


def appel(action: str, *, delai: float = 60, **params):
    requete = json.dumps({"action": action, "version": VERSION, "params": params}).encode("utf-8")
    try:
        with urllib.request.urlopen(urllib.request.Request(URL, requete), timeout=delai) as r:
            reponse = json.loads(r.read().decode("utf-8"))
    except (OSError, ValueError) as ex:
        raise ErreurAnki(f"AnkiConnect injoignable sur {URL} (Anki ouvert ? extension installée ?) : {ex}")
    if reponse.get("error"):
        raise ErreurAnki(f"AnkiConnect, {action} : {reponse['error']}")
    return reponse["result"]


def journal_revisions(cartes) -> dict:
    """`getReviewsOfCards` par lot ; si Anki renvoie une erreur pour le lot (18/11/2026 : « Internal API error »
    sur une seule carte), on reprend carte par carte et une carte illisible compte comme jamais revue (elle
    reste à apprendre : le cas le plus prudent), avec un avertissement."""
    try:
        return appel("getReviewsOfCards", cards=[str(c) for c in cartes], delai=60)
    except ErreurAnki:
        res = {}
        for c in cartes:
            try:
                res.update(appel("getReviewsOfCards", cards=[str(c)], delai=20))
            except ErreurAnki as ex:
                print(f"Avertissement : journal de révision illisible pour la carte {c} ({ex}) ; "
                      "comptée comme jamais revue.", file=sys.stderr)
        return res


class ClientAnki:
    """Lecture seule dans Anki, pour le plan : quelles cartes sont encore « nouvelles » (`is:new`).

    Même interface que le faux client des tests : disponible(), ids_nouveaux(ids), nids_nouveaux(nids),
    nids_a_apprendre(nids, donnees).
    Ne modifie jamais Anki."""
    LOT = 40

    def disponible(self) -> bool:
        try:
            appel("version", delai=1.5)
            return True
        except ErreurAnki:
            return False

    def ids_nouveaux(self, ids) -> set[str]:
        """Parmi les ids de cartes du système, ceux dont la carte est encore nouvelle dans Anki."""
        res: set[str] = set()
        ids = list(ids)
        for k in range(0, len(ids), self.LOT):
            requete = " or ".join(f'"Id:{i}"' for i in ids[k:k + self.LOT])
            notes = appel("findNotes", query=f"({requete}) {PAS_APPRISE}", delai=20)
            if notes:
                res |= {n["fields"]["Id"]["value"] for n in appel("notesInfo", notes=notes, delai=20)}
        return res

    def ids_neufs(self, ids) -> set[str]:
        """Parmi les ids de cartes du système, ceux dont la carte n'a jamais été vue dans Anki (`is:new`) :
        une carte commencée (en apprentissage) n'en est plus une (12/12/2026 : quota en vraies nouvelles)."""
        res: set[str] = set()
        ids = list(ids)
        for k in range(0, len(ids), self.LOT):
            requete = " or ".join(f'"Id:{i}"' for i in ids[k:k + self.LOT])
            notes = appel("findNotes", query=f"({requete}) is:new -is:suspended", delai=20)
            if notes:
                res |= {n["fields"]["Id"]["value"] for n in appel("notesInfo", notes=notes, delai=20)}
        return res

    def nids_nouveaux(self, nids) -> set[int]:
        """Parmi ces notes (anciennes cartes), celles qui ont encore une carte nouvelle."""
        res: set[int] = set()
        nids = list(nids)
        for k in range(0, len(nids), 200):
            res |= set(appel("findNotes", query=f"nid:{','.join(map(str, nids[k:k + 200]))} {PAS_APPRISE}", delai=20))
        return res

    def nids_a_apprendre(self, nids, donnees=None) -> set[int]:
        """Anciennes notes encore à apprendre (règle du 18/11/2026 : seul ECG dit ce que l'utilisateur sait).

        Une note ECG suit Anki (`nids_nouveaux`). Une note hors ECG (AoutLicenceMath, Centrale, …) déjà apprise
        dans Anki compte comme jamais faite tant qu'elle n'a pas été revue (journal de révision d'Anki) le jour
        où le plan l'a donnée ou après : `donnees` = {nid: premier jour donné, AAAA-MM-JJ}. Suspendue : écartée."""
        nids = [int(n) for n in nids]
        res = self.nids_nouveaux(nids)
        reste = [n for n in nids if n not in res]
        if not reste:
            return res
        sauf_ecg = " ".join(f'-"deck:{p}"' for p in ECG)          # deck: inclut les sous-paquets
        hors: set[int] = set()
        for k in range(0, len(reste), 200):
            hors |= set(appel("findNotes", query=f"nid:{','.join(map(str, reste[k:k + 200]))} -is:suspended {sauf_ecg}",
                              delai=20))
        return res | (hors - self.nids_revus_depuis(hors, donnees or {}))

    def nids_revus_depuis(self, nids, donnees) -> set[int]:
        """Notes dont une carte a une révision dans Anki le jour `donnees[nid]` ou après (lecture seule)."""
        nids = [n for n in nids if n in donnees]
        if not nids:
            return set()
        cartes = []
        for k in range(0, len(nids), 200):
            cartes += appel("findCards", query=f"nid:{','.join(map(str, nids[k:k + 200]))}", delai=20)
        note = {c["cardId"]: c["note"] for c in appel("cardsInfo", cards=cartes, delai=60)}
        revus: set[int] = set()
        for k in range(0, len(cartes), 200):
            journal = journal_revisions(cartes[k:k + 200])
            for cid, revs in journal.items():
                n = note.get(int(cid))
                debut = dt.datetime.combine(dt.date.fromisoformat(str(donnees[n])), dt.time()).timestamp() * 1000
                if any(r["id"] >= debut for r in revs):
                    revus.add(n)
        return revus


# ------------------------------------------------------------------ rattachement (pur)
def matiere_ancien(deck: str) -> str | None:
    """Matière d'un ancien paquet `tg::Maths::AoutLicenceMath::<TH mesure|Topologie>::...`."""
    morceaux = deck.split("::")
    return MATIERE_ANCIEN.get(morceaux[3]) if deck.startswith(PREFIXE + "::") and len(morceaux) > 3 else None


def est_td(deck: str) -> bool:
    return bool(re.fullmatch(r"TD\d+", deck.split("::")[-1]))


def cible(deck: str, rattaches, ancien=None) -> tuple[str | None, str]:
    """(paquet cible, motif) d'une note de l'ancien paquet `deck`.

    `rattaches` : [(matière, chapitre)] des notions qui citent la note (couverture.yaml).
    `ancien` : (matière, chapitre, exercices) lu dans rattachement_ancien.yaml, ou None ; utilisé seulement
    si la couverture ne donne aucun chapitre dans la matière de l'ancien paquet.
    Motifs : rattache, ambigu (plusieurs chapitres, on prend le premier du poly), classe (rattachement par
    lot), autre_matiere (seules des notions d'une autre matière : va dans « Autres »), sans_rattachement,
    matiere_inconnue (cible None : la note ne bouge pas)."""
    m = matiere_ancien(deck)
    if m is None:
        return None, "matiere_inconnue"
    memes = sorted({r for r in rattaches if r[0] == m}, key=lambda r: E.cle_sc(r[1]))
    if not memes and ancien and ancien[0] == m:
        return A.nom_paquet(m, ancien[1], exercice=est_td(deck) or bool(ancien[2])), "classe"
    autres = f"tg::Maths::L3 Paris Cité::{A.MATIERES[m]}::{AUTRES}"
    if not memes:
        return autres, ("autre_matiere" if rattaches else "sans_rattachement")
    paquet = A.nom_paquet(m, memes[0][1], exercice=est_td(deck))
    return paquet, ("ambigu" if len({r[1] for r in memes}) > 1 else "rattache")


def est_ecg(deck: str) -> bool:
    """Paquets ECG (1ère et 2e année) : ce que l'utilisateur sait ; aucune de leurs notes ne bouge."""
    return any(deck == p or deck.startswith(p + "::") for p in ECG)


def cible_prerequis(deck: str, prereq) -> tuple[str | None, str]:
    """(paquet cible, motif) d'une note citée par des notions prérequis, quel que soit son paquet source.
    `prereq` : [(matière, chapitre)] de ces notions ; plusieurs : la première matière puis l'ordre du poly.
    Motifs : ecg (jamais déplacée), sans_prerequis (cible None), prerequis."""
    if est_ecg(deck):
        return None, "ecg"
    if not prereq:
        return None, "sans_prerequis"
    m, chapitre = sorted(set(prereq), key=lambda r: (E.MATIERES.index(r[0]), E.cle_sc(r[1])))[0]
    return A.nom_paquet(m, chapitre), "prerequis"


def cible_fusion(deck: str, rattaches, ancien=None, prereq=None) -> tuple[str | None, str]:
    """`cible`, plus l'option --prerequis : une note ECG ne bouge jamais ; une note citée par un prérequis
    (`prereq` non vide) va dans le chapitre du prérequis, sauf si la couverture la rattache déjà à un chapitre
    de la matière de son ancien paquet AoutLicenceMath (motifs rattache, ambigu)."""
    if est_ecg(deck):
        return None, "ecg"
    paquet, motif = cible(deck, rattaches, ancien)
    if prereq and motif not in ("rattache", "ambigu"):
        return cible_prerequis(deck, prereq)
    return paquet, motif


def _cle_nom(chapitre: str) -> str:
    return re.sub(r"[\$\^\{}]", "", chapitre)


def noms_chapitres(racine=RACINE) -> dict[str, tuple[str, str]]:
    """nom normalisé -> (matière, nom de chapitre) ; les noms des cartes de cours priment sur ceux de
    notions.yaml (« Espaces Lp » et non « Espaces $L^p$ »), car c'est leur paquet qui existe."""
    racine = Path(racine)
    res: dict[str, tuple[str, str]] = {}
    for n in E.charger_notions(racine).values():
        if n.get("chapitre"):
            res[_cle_nom(n["chapitre"])] = (n["matiere"], n["chapitre"])
    for c in E.charger_cartes(racine):
        if c.get("chapitre"):
            res[_cle_nom(c["chapitre"])] = (c["matiere"], c["chapitre"])
    return res


def index_notes(racine=RACINE, prerequis_seuls: bool = False) -> dict[int, list[tuple[str, str]]]:
    """nid -> [(matière, chapitre)] : couverture.yaml (nid -> notion) puis notions.yaml (notion -> chapitre).
    `prerequis_seuls` : seulement les notions `type: prerequis`."""
    racine = Path(racine)
    notions = E.charger_notions(racine)
    noms = noms_chapitres(racine)
    res: dict[int, list] = defaultdict(list)
    for m in E.MATIERES:
        for k, v in (E.charger_yaml(racine / "matieres" / m / "couverture.yaml", {}) or {}).items():
            n = notions.get(k)
            if not n or not n.get("chapitre"):
                continue
            if prerequis_seuls and n.get("type") != "prerequis":
                continue
            chapitre = noms[_cle_nom(n["chapitre"])][1]
            for nid in (v or {}).get("notes") or []:
                res[int(nid)].append((n["matiere"], chapitre))
    return res


def charger_ancien(racine=RACINE) -> dict[int, tuple[str, str, bool]]:
    """nid -> (matière, chapitre, exercices) lu dans inventaire/anki/rattachement_ancien.yaml (absent : {}).
    Les valeurs null (hors poly) sont ignorées ; un chapitre inconnu des cours est une erreur."""
    donnees = E.charger_yaml(Path(racine) / RATTACHEMENT, {}) or {}
    noms = noms_chapitres(racine)
    res = {}
    for nid, v in donnees.items():
        if v is None:
            continue
        chapitre, exo = (v, False) if isinstance(v, str) else (v["chapitre"], bool(v.get("exercices")))
        if _cle_nom(chapitre) not in noms:
            raise SystemExit(f"{RATTACHEMENT} : chapitre inconnu pour {nid} ({chapitre})")
        matiere, nom = noms[_cle_nom(chapitre)]
        res[int(nid)] = (matiere, nom, exo)
    return res


# ------------------------------------------------------------------ fusion
def notes_hors_ligne(racine=RACINE, prereq=None) -> list[tuple[int, str, str]]:
    """(nid, ancien paquet, premier champ) lus dans l'instantané inventaire/anki/notes.jsonl : les notes
    AoutLicenceMath, plus (option --prerequis) celles citées par un prérequis (`prereq` : nid -> ...)."""
    res = []
    for ligne in (Path(racine) / "inventaire" / "anki" / "notes.jsonl").read_text(encoding="utf-8").splitlines():
        n = json.loads(ligne)
        if n["deck"].startswith(PREFIXE) or int(n["id"]) in (prereq or {}):
            res.append((int(n["id"]), n["deck"], (n.get("champs") or [""])[0]))
    return res


def plan_fusion(notes, index, ancien=None, prereq=None) -> dict[int, tuple[str | None, str]]:
    ancien, prereq = ancien or {}, prereq or {}
    return {nid: cible_fusion(deck, index.get(nid, []), ancien.get(nid), prereq.get(nid)) for nid, deck, _ in notes}


def bougent(plan) -> int:
    """Notes réellement déplacées par `fusionner` (les « hors poly » restent dans leur ancien paquet)."""
    return sum(1 for c, m in plan.values() if c and m != "sans_rattachement")


def resume(notes, plan, index) -> list[str]:
    L = []
    par_cible = Counter(c for c, _ in plan.values() if c)
    L.append(f"{len(notes)} notes examinées ({sum(d.startswith(PREFIXE) for _, d, _ in notes)} dans {PREFIXE})")
    L.append(f"Notes qui bougeraient : {bougent(plan)}, dont {sum(m == 'prerequis' for _, m in plan.values())} "
             f"par --prerequis ; notes ECG laissées en place : {sum(m == 'ecg' for _, m in plan.values())}")
    for paquet, n in sorted(par_cible.items()):
        L.append(f"  {n:4} {paquet}")
    motifs = Counter(m for _, m in plan.values())
    L.append("Motifs : " + ", ".join(f"{m} {n}" for m, n in sorted(motifs.items())))
    for motif, titre in (("ambigu", "Rattachements ambigus (plusieurs chapitres, le premier du poly est retenu)"),
                         ("autre_matiere", "Notions d'une autre matière seulement (rangées dans « Autres »)"),
                         ("matiere_inconnue", "Matière de l'ancien paquet inconnue (note non déplacée)"),
                         ("prerequis", "Notes citées par un prérequis (--prerequis)"),
                         ("ecg", "Notes des paquets ECG (jamais déplacées)")):
        lignes = [(nid, d, f) for nid, d, f in notes if plan[nid][1] == motif]
        if lignes:
            L.append(f"{titre} : {len(lignes)}")
            for nid, d, f in lignes:
                chap = sorted({c for _, c in index.get(nid, [])}, key=E.cle_sc)
                L.append(f"  {nid} [{d.split('::', 3)[-1]}] {_propre(f)} -> {', '.join(chap) or '-'}")
    sans = [(nid, d, f) for nid, d, f in notes if plan[nid][1] == "sans_rattachement"]
    par_ancien = Counter(d.split("::", 3)[-1] for _, d, _ in sans)
    L.append(f"Hors de tous les chapitres (rangées dans « Autres ») : {len(sans)}")
    for d, n in sorted(par_ancien.items()):
        L.append(f"  {n:4} {d}")
    return L


def _propre(texte: str, n: int = 70) -> str:
    texte = html.unescape(re.sub(r"<[^>]+>", " ", texte or ""))
    texte = re.sub(r"\s+", " ", texte).strip()
    return texte if len(texte) <= n else texte[: n - 1] + "…"


def chemin_annulation(racine=RACINE, prefixe: str = "fusion") -> Path:
    dossier = Path(racine) / "anki" / "export"
    dossier.mkdir(parents=True, exist_ok=True)
    jour = dt.date.today().isoformat()
    p, k = dossier / f"{prefixe}-{jour}.csv", 1
    while p.exists():
        k += 1
        p = dossier / f"{prefixe}-{jour}-{k}.csv"
    return p


def fusionner(dry_run: bool, racine=RACINE, prerequis: bool = False) -> int:
    index = index_notes(racine)
    ancien = charger_ancien(racine)
    prereq = index_notes(racine, prerequis_seuls=True) if prerequis else {}
    if dry_run:
        notes = notes_hors_ligne(racine, prereq)
        plan = plan_fusion(notes, index, ancien, prereq)
        print("\n".join(resume(notes, plan, index)))
        print("[dry-run] hors ligne depuis notes.jsonl, rien n'a été modifié")
        return 0

    nids = appel("findNotes", query=f'"deck:{PREFIXE}"')
    if prereq:
        nids = sorted(set(nids) | set(appel("findNotes", query="nid:" + ",".join(map(str, sorted(prereq))))))
    infos = appel("notesInfo", notes=nids)
    cartes = {c["cardId"]: c for c in appel("cardsInfo", cards=[c for i in infos for c in i["cards"]])}
    deplacements = []     # (carte, ancien, nouveau)
    notes_ciblees: dict[str, list[int]] = defaultdict(list)
    notes = []
    for i in infos:
        toutes = [cartes[c] for c in i["cards"]]
        if any(est_ecg(c["deckName"]) for c in toutes):
            continue                                  # une note ECG ne bouge jamais, même citée par un prérequis
        anciens = [c for c in toutes if c["deckName"].startswith(PREFIXE)]
        if not anciens and i["noteId"] in prereq:
            anciens = [c for c in toutes if not c["deckName"].startswith("tg::Maths::L3 Paris Cité")]
        if not anciens:
            continue
        deck = anciens[0]["deckName"]
        premier = next(iter(i["fields"].values()))["value"] if i.get("fields") else ""
        notes.append((i["noteId"], deck, premier))
        paquet, motif = cible_fusion(deck, index.get(i["noteId"], []), ancien.get(i["noteId"]), prereq.get(i["noteId"]))
        # Hors poly (chapitres pas encore vus) : l'utilisateur veut les laisser dans l'ancien paquet (08/11/2026).
        if paquet is None or motif == "sans_rattachement":
            continue
        if deck.startswith(PREFIXE):
            notes_ciblees[paquet].append(i["noteId"])     # étiquette AoutLicenceMath : seulement ses notes
        deplacements += [(c["cardId"], c["deckName"], paquet) for c in anciens]
    plan = plan_fusion(notes, index, ancien, prereq)
    print("\n".join(resume(notes, plan, index)))
    if not deplacements:
        print("Rien à déplacer.")
        return 0

    annulation = chemin_annulation(racine)
    with annulation.open("w", encoding="utf-8", newline="") as f:      # écrit AVANT toute modification
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(EN_TETE)
        w.writerows(deplacements)
    print(f"Fichier d'annulation : {annulation.as_posix()}")

    par_paquet: dict[str, list[int]] = defaultdict(list)
    for carte, _, nouveau in deplacements:
        par_paquet[nouveau].append(carte)
    for paquet, ids in sorted(par_paquet.items()):
        appel("createDeck", deck=paquet)
        appel("changeDeck", cards=ids, deck=paquet)
    if notes_ciblees:
        appel("addTags", notes=[n for ids in notes_ciblees.values() for n in ids], tags=ETIQUETTE)
    print(f"{len(deplacements)} cartes déplacées dans {len(par_paquet)} paquets, étiquette « {ETIQUETTE} » ajoutée. "
          f"Aucun paquet supprimé.")
    return 0


L3 = "tg::Maths::L3 Paris Cité"
SOUS_PAQUETS = ("Cours", "Exercices")


def plan_rangement(cartes) -> tuple[list[tuple[int, str, str]], int]:
    """([(carte, paquet du chapitre, sous-paquet ::Cours)], cartes dans un paquet filtré) pour les cartes
    `(id, paquet)` trouvées sous L3. Seules bougent celles posées directement dans un paquet de chapitre
    `L3::<Matière>::<Chapitre>` ; celles d'un sous-paquet (`::Cours`, `::Exercices`) ne bougent pas."""
    deplacements, filtrees = [], 0
    for carte, deck in cartes:
        if not deck.startswith(L3 + "::"):
            filtrees += 1                       # `deck:` trouve aussi une carte prêtée à un paquet filtré
            continue
        morceaux = deck.split("::")
        # « Hors poly » (tri du 17/11/2026) n'est pas un chapitre : ses cartes suspendues y restent.
        if len(morceaux) == len(L3.split("::")) + 2 and morceaux[-1] not in SOUS_PAQUETS + ("Hors poly",):
            deplacements.append((carte, deck, deck + "::Cours"))
    return deplacements, filtrees


def ranger(dry_run: bool, racine=RACINE) -> int:
    ids = appel("findCards", query=f'"deck:{L3}"')
    infos = appel("cardsInfo", cards=ids) if ids else []
    deplacements, filtrees = plan_rangement((c["cardId"], c["deckName"]) for c in infos)
    par_chapitre = Counter(ancien for _, ancien, _ in deplacements)
    for deck, n in sorted(par_chapitre.items()):
        print(f"  {n:4} {deck[len(L3) + 2:]} -> ::Cours")
    print(f"{len(deplacements)} cartes de cours dans {len(par_chapitre)} chapitres"
          + (f" ; {filtrees} cartes dans un paquet filtré, laissées (relancer après l'avoir vidé)" if filtrees else ""))
    if dry_run or not deplacements:
        print("[dry-run] rien n'a été modifié" if dry_run else "Rien à déplacer.")
        return 0
    annulation = chemin_annulation(racine, "ranger")
    with annulation.open("w", encoding="utf-8", newline="") as f:      # écrit AVANT toute modification
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(EN_TETE)
        w.writerows(deplacements)
    print(f"Fichier d'annulation : {annulation.as_posix()}")
    for deck in sorted(par_chapitre):
        cours = deck + "::Cours"
        appel("createDeck", deck=cours)
        options = appel("getDeckConfig", deck=deck)
        if options and options.get("id") is not None:
            appel("setDeckConfigId", decks=[cours], configId=options["id"])     # mêmes options que le chapitre
        appel("changeDeck", cards=[c for c, ancien, _ in deplacements if ancien == deck], deck=cours)
    print(f"{len(deplacements)} cartes rangées dans {len(par_chapitre)} sous-paquets « Cours ». Aucun paquet supprimé.")
    return 0


def annuler(fichier: str) -> int:
    with open(fichier, encoding="utf-8", newline="") as f:
        lignes = list(csv.DictReader(f, delimiter=";"))
    par_ancien: dict[str, list[int]] = defaultdict(list)
    for r in lignes:
        par_ancien[r["ancien"]].append(int(r["carte"]))
    for paquet, ids in sorted(par_ancien.items()):
        appel("createDeck", deck=paquet)          # sans effet si le paquet existe
        appel("changeDeck", cards=ids, deck=paquet)
    print(f"{len(lignes)} cartes remises dans {len(par_ancien)} anciens paquets. "
          f"L'étiquette « {ETIQUETTE} » reste sur les notes (à retirer à la main si besoin).")
    return 0


def importer(paquets: list[str]) -> int:
    for p in paquets:
        chemin = Path(p).resolve()
        if not chemin.exists():
            raise SystemExit(f"Introuvable : {chemin}")
        ok = appel("importPackage", path=str(chemin))
        print(f"{'importé' if ok else 'ÉCHEC'} : {chemin.as_posix()}")
    return 0


# ------------------------------------------------------------------ transfert de progression (09/12/2026)
CHAMPS_ETAT = ("type", "queue", "due", "ivl", "factor", "reps", "lapses", "left")


def etat_carte(info: dict) -> dict:
    """État de planification d'une carte (cardsInfo) sous les noms de `setSpecificValueOfCard`. Une carte
    suspendue ou enfouie (queue < 0) reprend la file de son type, pour ne pas suspendre la carte du poly."""
    e = {k: info.get("interval" if k == "ivl" else k, 0) for k in CHAMPS_ETAT}
    if e["queue"] < 0:
        e["queue"] = {0: 0, 1: 1, 2: 2, 3: 1}.get(e["type"], 0)
    return e


def plan_transfert(paires: dict, infos: dict) -> list[dict]:
    """Fonction pure. `paires` : le journal (id UVSQ -> entrée) ; `infos` : id de carte du système -> cardsInfo
    (carte absente d'Anki : pas de clé). Une action par carte UVSQ `doublon` dont `transfert` est vide :
      « absente » (carte UVSQ pas dans Anki : rien à faire, on le note) ;
      « attente » (une carte du poly pas encore importée : rien maintenant, on réessaiera) ;
      « pret » : `copies` [(id du poly, état à poser, état d'avant)], puis suspension de la carte UVSQ.
    On ne recopie que sur une carte du poly neuve (type 0), depuis une carte UVSQ en révision (type 2) ; si plusieurs
    cartes UVSQ visent la même carte du poly, la plus avancée (intervalle, puis nombre de révisions) l'emporte."""
    a_faire = {u: e for u, e in paires.items()
               if (e or {}).get("verdict") == "doublon" and not e.get("transfert")}
    actions, prets = [], []
    for u, e in a_faire.items():
        pcs = list(e.get("cartes_poly") or [])
        if u not in infos:
            actions.append({"uvsq": u, "statut": "absente", "copies": [], "note": "carte UVSQ absente d'Anki"})
        elif not pcs or any(p not in infos for p in pcs):
            manque = [p for p in pcs if p not in infos]
            actions.append({"uvsq": u, "statut": "attente", "copies": [],
                            "note": "carte du poly pas encore dans Anki : " + ", ".join(manque)})
        else:
            prets.append(u)

    def rang(u):
        return infos[u].get("interval", 0), infos[u].get("reps", 0)

    meilleure: dict[str, str] = {}
    for u in prets:
        if infos[u].get("type", 0) == 2:
            for p in a_faire[u]["cartes_poly"]:
                if p not in meilleure or rang(u) > rang(meilleure[p]):
                    meilleure[p] = u
    for u in prets:
        copies, notes = [], []
        for p in a_faire[u]["cartes_poly"]:
            if infos[u].get("type", 0) == 0:
                notes.append(f"{p} : rien à recopier (carte UVSQ neuve)")
            elif infos[u].get("type", 0) != 2:
                notes.append(f"{p} : rien (carte UVSQ en apprentissage, non recopiable : la carte du poly reste neuve)")
            elif infos[p].get("type", 0) != 0:
                notes.append(f"{p} : rien (carte du poly déjà travaillée)")
            elif meilleure.get(p) != u:
                notes.append(f"{p} : rien (reçoit l'état de {meilleure.get(p)}, plus avancée)")
            else:
                copies.append((p, etat_carte(infos[u]), etat_carte(infos[p])))
        actions.append({"uvsq": u, "statut": "pret", "copies": copies, "note": " ; ".join(notes)})
    return actions


def poser_etat(carte: int, e: dict) -> None:
    """Met une carte neuve dans l'état de révision `e` (etat_carte d'une carte de type 2) : échéance par la
    commande native `setDueDate` (« 0 » d'abord, pour lire le numéro du jour d'Anki), puis ivl, reps, lapses
    et factor, que `setSpecificValueOfCard` accepte en entiers."""
    appel("setDueDate", cards=[carte], days="0")
    aujourd_hui = appel("cardsInfo", cards=[carte])[0]["due"]
    appel("setDueDate", cards=[carte], days=f"{max(0, e['due'] - aujourd_hui)}!")
    valeurs = {"ivl": e["ivl"], "reps": e["reps"], "lapses": e["lapses"]}
    if e["factor"] >= 1300:
        valeurs["factor"] = e["factor"]
    appel("setSpecificValueOfCard", card=carte, keys=list(valeurs), newValues=list(valeurs.values()),
          warning_check=True)


def infos_par_id(ids) -> dict:
    """cardsInfo des cartes du système (par leur champ Id), par lots ; une clé `nid:<n>` désigne la carte d'une
    ancienne note (tri des anciennes cartes de topologie, 09/12/2026)."""
    res = {}
    for i in sorted(i for i in ids if i.startswith("nid:")):
        cartes = appel("findCards", query=i, delai=20)
        if len(cartes) == 1:                     # une note à plusieurs cartes n'est pas transférée
            res[i] = appel("cardsInfo", cards=cartes, delai=20)[0]
    ids = sorted(i for i in ids if not i.startswith("nid:"))
    for k in range(0, len(ids), ClientAnki.LOT):
        requete = " or ".join(f'"Id:{i}"' for i in ids[k:k + ClientAnki.LOT])
        cartes = appel("findCards", query=f"({requete})", delai=20)
        for info in (appel("cardsInfo", cards=cartes, delai=20) if cartes else []):
            res[info["fields"]["Id"]["value"]] = info
    return res


def ecrire_journal(chemin: Path, data: dict) -> None:
    """Réécrit le journal en gardant son en-tête de commentaires."""
    entete = [l for l in chemin.read_text(encoding="utf-8").splitlines(True) if l.startswith("#")]
    corps = yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000)
    chemin.write_text("".join(entete) + corps, encoding="utf-8")


def transferer(dry_run: bool, racine=RACINE) -> int:
    journaux = [f for f in sorted((Path(racine) / "state").glob("tri_*.yaml"))
                if "paires" in (E.charger_yaml(f, {}) or {})]    # tri_anciennes.yaml n'a pas ce format
    if not journaux:
        print("Aucun journal state/tri_*.yaml avec des paires.")
        return 0
    jour = dt.date.today().isoformat()
    for chemin in journaux:
        data = E.charger_yaml(chemin, {}) or {}
        paires = data.get("paires") or {}
        ids = {i for u, e in paires.items() if (e or {}).get("verdict") == "doublon"
               for i in [u, *((e or {}).get("cartes_poly") or [])]}
        infos = infos_par_id(ids)
        actions = plan_transfert(paires, infos)
        compte = Counter(a["statut"] for a in actions)
        print(f"{chemin.name} : {len(actions)} doublons à traiter {dict(compte)}, "
              f"{sum(len(a['copies']) for a in actions)} états à recopier")
        for a in actions:
            copies = ", ".join(f"{p} <- ivl {e['ivl']} j, {e['reps']} rév." for p, e, _ in a["copies"])
            sep = " ; " if copies and a["note"] else ""
            print(f"  {a['uvsq']} [{a['statut']}] {copies}{sep}{a['note']}")
        if dry_run:
            continue
        for a in actions:
            if a["statut"] == "attente":
                continue
            for p, e, _ in a["copies"]:
                poser_etat(infos[p]["cardId"], e)
            if a["statut"] == "pret":
                appel("suspend", cards=[infos[a["uvsq"]]["cardId"]])
            paires[a["uvsq"]]["transfert"] = {
                "date": jour, "suspendue": a["statut"] == "pret",
                "copie": [{"carte_poly": p, "etat": e, "avant": av} for p, e, av in a["copies"]] or None,
                "note": a["note"] or None}
        ecrire_journal(chemin, data)
        print(f"Journal mis à jour : {chemin.as_posix()}")
    if dry_run:
        print("[dry-run] rien n'a été modifié dans Anki ni dans le journal")
    return 0


def module_vertes(racine=RACINE):
    spec = importlib.util.spec_from_file_location("module_vertes", racine / "anki" / "module_vertes" / "vertes.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def programme_anki(ctx, infos) -> dict:
    """27/12/2026 : ce que le module Anki doit savoir du programme (`programme.json`) : la date de chaque examen, et par
    chapitre les notes de cours hors programme (« tout » si aucune carte du chapitre n'y est). Une ancienne carte peut servir
    à plusieurs notions : une seule au programme suffit."""
    import plan as P
    V, notions, lim = module_vertes(), ctx["notions"], ctx.get("avancement") or {}
    par_id = {c["id"]: c.get("notion") for c in ctx["cartes"]}
    par_nid = defaultdict(list)
    for i, v in (ctx.get("couverture") or {}).items():
        for n in v.get("notes") or []:
            par_nid[int(n)].append(i)

    def au_programme(n):
        return bool(n.get("chapitre") and n.get("sous_chapitre")
                    and P._dans_limite(P._sc_notion(n), lim.get(n["matiere"])))
    dedans, hors = defaultdict(set), defaultdict(set)
    for c in infos:
        chapitre = c["chapitre"]
        i = par_id.get((c["fields"].get("Id") or {}).get("value", "").strip())
        ns = [notions[j] for j in ([i] if i else par_nid.get(c["note"], [])) if j in notions]
        (dedans if any(map(au_programme, ns)) else hors)[chapitre].add((c["note"], bool(ns)))
    res = {ch: sorted(i for i, connue in hors[ch] if connue) if dedans[ch] else "tout" for ch in sorted(hors)}
    courts = {"Topologie": "topologie", "Modélisation": "modelisation", "Mesure": "mesure", "Probabilités": "proba"}
    return {"examens": {m: str(E.examen_matiere(ctx["dispo"], courts[c])) for m, c in V.MATIERES.items()},
            "hors": {k: v for k, v in res.items() if v}}


def exos_hors(ctx, infos, anciens) -> tuple[list[int], list[int]]:
    """01/01/2027 (demande de l'utilisateur : « seulement ceux qui sont au programme ») : notes d'exercices hors programme, et
    notes sans fiche (gardées dans les paquets). `anciens` : `state/anciens_exercices.yaml`, pour les cartes d'avant le harness."""
    import plan as P
    exos, lim = {e["id"]: e for e in ctx["exercices"]}, ctx.get("avancement") or {}
    par_id, plus = {c["id"]: c.get("exercice") for c in ctx["cartes"]}, P.ids_en_plus(ctx)
    hors, inconnus = set(), set()
    for c in infos:
        i = par_id.get((c["fields"].get("Id") or {}).get("value", "").strip()) or anciens.get(c["note"])
        if i not in exos:
            inconnus.add(c["note"])
        elif i not in plus and not P._dans_limite(exos[i].get("sous_chapitre"), lim.get(exos[i]["matiere"])):
            hors.add(c["note"])
    return sorted(hors), sorted(inconnus)


def dossier_module() -> Path:
    return Path(os.environ["APPDATA"]) / "Anki2" / "addons21" / "prof_maths_vertes"


def vertes() -> int:
    """Compte les paquets du jour ; code 1 si une carte de L3 qui devrait y être n'y est pas (module absent ou pas passé)."""
    racines = ("Vertes du jour", "Exercices du jour")
    dedans = "(" + " or ".join(f'"deck:{r}"' for r in racines) + ")"
    f, V = dossier_module() / "programme.json", module_vertes()
    hors = V.sauf((json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}).get("exos_hors"))
    cartes = f'"deck:tg::Maths::L3 Paris Cité" -is:suspended ((is:due -({V.DEMO} -tag:exercice)) or (is:new tag:exercice)){hors}'
    par = defaultdict(Counter)
    for c in appel("cardsInfo", cards=appel("findCards", query=dedans)):
        racine, *reste = c["deckName"].split("::")
        par[racine][reste[0]] += 1
    for r in racines:
        print(f"{r} : {sum(par[r].values())} (" + ", ".join(f"{k} : {n}" for k, n in sorted(par[r].items())) + ")")
    if appel("findCards", query='"deck:Cours en apprentissage"'):
        print("Paquets faits par l'ancien module (cartes en apprentissage à part) : installer-module, puis relancer Anki.")
    dehors = len(appel("findCards", query=f"{cartes} -{dedans}"))
    if dehors:
        print(f"{dehors} cartes de L3 pas encore dans ces paquets (devenues dues ou importées depuis). Dans Anki : Outils → "
              "Refaire les paquets du jour. Menu absent : installer-module, puis relancer Anki.")
    return 1 if dehors else 0


def installer_module(racine=RACINE) -> int:
    cible_module = dossier_module()
    if not cible_module.parent.is_dir():
        raise SystemExit(f"Dossier des modules Anki introuvable : {cible_module.parent}")
    cible_module.mkdir(exist_ok=True)
    for f in ("__init__.py", "vertes.py"):
        shutil.copyfile(racine / "anki" / "module_vertes" / f, cible_module / f)
    import plan as P
    infos = []
    for ch in sorted({"::".join(d.split("::")[3:5]) for d in appel("deckNames")          # `deck:` trouve aussi les cartes
                      if d.startswith("tg::Maths::L3 Paris Cité::") and d.count("::") >= 4}):      # prêtées à un paquet du jour
        ids = appel("findCards", query=f'"deck:tg::Maths::L3 Paris Cité::{ch}" -tag:exercice')
        infos += [{**c, "chapitre": ch} for c in appel("cardsInfo", cards=ids)]
    ctx, V = P.contexte(), module_vertes()
    data = programme_anki(ctx, infos)
    exos = appel("cardsInfo", cards=appel("findCards", query=f'"deck:{V.BASE}" {V.EXO}'))
    data["exos_hors"], inconnus = exos_hors(ctx, exos, E.charger_yaml(racine / "state" / "anciens_exercices.yaml", {}) or {})
    (cible_module / "programme.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print("Programme :", data["examens"], "; chapitres hors examen :", len(data["hors"]),
          "; exercices hors programme :", len(data["exos_hors"]))
    if inconnus:
        print(f"{len(inconnus)} cartes d'exercices sans fiche, gardées dans les paquets (à relier dans state/anciens_exercices.yaml) :", *inconnus)
    print(f"Module installé : {cible_module}. Relancer Anki.")
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("importer").add_argument("paquets", nargs="+")
    f = sp.add_parser("fusionner")
    f.add_argument("--dry-run", action="store_true")
    f.add_argument("--prerequis", action="store_true",
                   help="ranger aussi les notes citées par un prérequis L1-L2 (jamais une note ECG)")
    sp.add_parser("ranger").add_argument("--dry-run", action="store_true")
    sp.add_parser("annuler").add_argument("fichier")
    sp.add_parser("transferer").add_argument("--dry-run", action="store_true")
    sp.add_parser("vertes")
    sp.add_parser("installer-module")
    a = p.parse_args()
    try:
        if a.cmd == "vertes":
            return vertes()
        if a.cmd == "installer-module":
            return installer_module()
        if a.cmd == "importer":
            return importer(a.paquets)
        if a.cmd == "fusionner":
            return fusionner(a.dry_run, prerequis=a.prerequis)
        if a.cmd == "ranger":
            return ranger(a.dry_run)
        if a.cmd == "transferer":
            return transferer(a.dry_run)
        return annuler(a.fichier)
    except ErreurAnki as ex:
        raise SystemExit(str(ex))


if __name__ == "__main__":
    sys.exit(main())
