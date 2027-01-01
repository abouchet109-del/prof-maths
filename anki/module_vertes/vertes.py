"""Paquets filtrés du jour. Verte = révision due ; bleue = jamais vue ; en apprentissage = rouge.

- « Vertes du jour » : cours, vertes et cartes en apprentissage, par matière puis par chapitre ;
- « Exercices du jour » : tous les exercices, par matière puis par état (31/12/2026, demande de l'utilisateur ; avant : par
  état puis par matière) : bleus, à revoir (en apprentissage), verts, plus tard (déjà vus, pas encore dus) ; seulement ceux
  au programme des examens (01/01/2027, demande de l'utilisateur) : les autres restent dans leur paquet d'origine.

27/12/2026 (demandes de l'utilisateur) : les démos, travaillées pendant le cours, restent dans leur chapitre ; les cartes
de cours en apprentissage sont dans le paquet de leur chapitre (plus de paquet à part) ; un chapitre entamé par le
programme est donné en entier, sa partie hors programme à la fin. Matières numérotées par date d'examen ; un chapitre
entièrement hors programme, ou une matière dont l'examen est passé, va sous « Après les examens ». Le programme vient de
`programme.json`, écrit par `anki_connect.py installer-module` ; sans lui, tout reste par matière, dans l'ordre ci-dessous.

Demande de l'utilisateur (26/12/2026) : refaits chaque jour, sans rien trier à la main, par matière puis par chapitre.
Ce fichier n'importe pas l'interface d'Anki : il se teste sur une copie de la collection.
Il ne crée et ne supprime que des paquets FILTRÉS : les cartes gardent leur paquet d'origine et leur planning.
"""
import datetime as dt
import json
import re
from pathlib import Path

VERTES, EXERCICES, ROUGES = "Vertes du jour", "Exercices du jour", "Cours en apprentissage"
RACINES = (VERTES, EXERCICES, ROUGES)        # ROUGES : ancien paquet à part, encore là pour être retiré
BASE = "tg::Maths::L3 Paris Cité"
MATIERES = {"Topologie": "Topologie", "Modélisation": "Modélisation", "Mesure et intégration": "Mesure",
            "Probabilités 5": "Probabilités"}
VERSION = 5                                  # à augmenter si les paquets changent : ils sont refaits le jour même
CLE_JOUR = "prof_maths_vertes_jour"          # dans la collection, donc synchronisé : un seul PC construit chaque jour
# Paquets verts faits à la main le 23/12 : vidés (jamais supprimés), sinon ils retiennent leurs cartes.
ANCIENS = re.compile(r"\d\d-\d\d - (vertes .+|exos verts)")
LIBRE = "-is:suspended -deck:filtered"
VERTE = f"is:due -is:learn {LIBRE}"
ROUGE = f"is:due is:learn {LIBRE}"           # pas celles dont la prochaine étape est un autre jour
BLEUE = f"is:new {LIBRE}"
DUE = f"is:due {LIBRE}"                      # verte ou rouge
TARD = f"-is:new -is:due -is:buried {LIBRE}"  # déjà vue, prochaine révision un autre jour
ETATS = (("1 Bleus", BLEUE), ("2 À revoir", ROUGE), ("3 Verts", VERTE), ("4 Plus tard", TARD))   # jamais une carte dans deux
EXO = '(tag:exercice or "deck:*::Exercices" or "deck:*::Exercices::*")'
DEMO = r'(tag:preuve or tag:demonstration or "Recto:re:^(<[^>]+>|\s)*(Preuve|Démo)")'
APRES = "Après les examens"


def _q(nom):
    return '"deck:' + re.sub(r'([\\"*_])', r"\\\1", nom) + '"'


def sauf(notes):
    return f" -nid:{','.join(map(str, notes))}" if notes else ""


def programme():
    """{"examens": {matière: "AAAA-MM-JJ"}, "hors": {"matière::chapitre": "tout" ou [ids de notes]}, "exos_hors": [ids de
    notes]}, vide sans le fichier."""
    f = Path(__file__).with_name("programme.json")
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def voulus(noms, prog=None, jour=None):
    """{nom du paquet filtré: [recherches, dans l'ordre (2 au plus)]}, d'après les paquets de chapitre existants. Jamais une
    carte dans deux paquets."""
    prog, jour, res = prog or {}, str(jour or dt.date.today()), {}
    examens, hors = prog.get("examens") or {}, prog.get("hors") or {}
    sans = sauf(prog.get("exos_hors"))
    passees = {m for m in MATIERES if examens.get(m, "9999") <= jour}         # le jour de l'examen : déjà la suivante
    ordre = sorted(MATIERES, key=lambda m: (m in passees, examens.get(m, "9999")))
    for rang, m in enumerate(ordre, 1):
        court, prefixe = MATIERES[m], f"{BASE}::{m}::"
        nom = f"{rang} {court}" if examens else court
        for chap in sorted({n[len(prefixe):].split("::")[0] for n in noms if n.startswith(prefixe)}):
            h = "tout" if m in passees else hors.get(f"{m}::{chap}")
            cours = f"{_q(prefixe + chap)} {DUE} -{EXO} -{DEMO}"
            if not h or h == "tout":
                res[f"{VERTES}::{f'{APRES}::{court}' if h else nom}::{chap}"] = [cours]
            else:
                notes = f"nid:{','.join(map(str, h))}"
                res[f"{VERTES}::{nom}::{chap}"] = [f"{cours} -{notes}", f"{cours} {notes}"]
        for sous, etat in ETATS:
            res[f"{EXERCICES}::{nom}::{sous}"] = [f"{_q(f'{BASE}::{m}')} {etat} {EXO}{sans}"]
    return res


def construire(col):
    """Refait tous les paquets ; renvoie {nom: nombre de cartes}."""
    decks = {d.name: d.id for d in col.decks.all_names_and_ids(include_filtered=True)}
    filtres = {n: i for n, i in decks.items() if col.decks.is_filtered(i)}
    miens = {n: i for n, i in filtres.items() if n.split("::")[0] in RACINES}
    for n, i in filtres.items():
        if n in miens or ANCIENS.fullmatch(n):
            col.sched.empty_filtered_deck(i)
    faits = {}
    for nom, recherches in voulus(decks, programme()).items():
        pleines = {r: n for r in recherches if (n := len(col.find_cards(r)))}
        if not pleines:
            continue
        p = col.sched.get_or_create_filtered_deck(miens.get(nom, 0))
        p.name = nom
        p.config.reschedule = True
        del p.config.search_terms[:]
        for recherche in pleines:
            t = p.config.search_terms.add()
            t.search, t.limit, t.order = recherche, 9999, 6       # 6 : par date due
        col.sched.add_or_update_filtered_deck(p)
        faits[nom] = sum(pleines.values())
    vides = [i for n, i in miens.items() if n not in faits]   # filtrés et déjà vidés ci-dessus
    if vides:
        col.decks.remove(vides)
    _retirer_dossiers_vides(col)
    col.set_config(CLE_JOUR, [col.sched.today, VERSION])
    return faits


def _retirer_dossiers_vides(col):
    """Retire les sous-dossiers du jour restés sans paquet ni carte (jamais un paquet qui contient une carte)."""
    for d in sorted(col.decks.all_names_and_ids(), key=lambda d: -len(d.name)):
        if d.name.split("::")[0] in RACINES and not col.decks.is_filtered(d.id) and not col.decks.children(d.id) \
                and not col.db.scalar("select count() from cards where did=? or odid=?", d.id, d.id):
            col.decks.remove([d.id])


def a_faire(col):
    return col.get_config(CLE_JOUR, None) != [col.sched.today, VERSION]
