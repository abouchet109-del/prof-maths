"""Paquets filtrés « Vertes du jour » : une carte verte = révision due (ni bleue, ni en apprentissage).

Demande de l'utilisateur (26/12/2026) : refaits chaque jour, sans rien trier à la main, par matière puis par chapitre.
Ce fichier n'importe pas l'interface d'Anki : il se teste sur une copie de la collection.
Il ne crée et ne supprime que des paquets FILTRÉS : les cartes gardent leur paquet d'origine et leur planning.
"""
import re

RACINE = "Vertes du jour"
BASE = "tg::Maths::L3 Paris Cité"
MATIERES = {"Topologie": "Topologie", "Modélisation": "Modélisation", "Mesure et intégration": "Mesure",
            "Probabilités 5": "Probabilités"}
CLE_JOUR = "prof_maths_vertes_jour"          # dans la collection, donc synchronisé : un seul PC construit chaque jour
# Paquets verts faits à la main le 23/12 : vidés (jamais supprimés), sinon ils retiennent leurs cartes.
ANCIENS = re.compile(r"\d\d-\d\d - (vertes .+|exos verts)")
VERTE = "is:due -is:learn -is:suspended -deck:filtered"
EXO = '(tag:exercice or "deck:*::Exercices" or "deck:*::Exercices::*")'


def _q(nom):
    return '"deck:' + re.sub(r'([\\"*_])', r"\\\1", nom) + '"'


def voulus(noms):
    """{nom du paquet filtré: recherche}, d'après les paquets de chapitre existants."""
    res = {}
    for m, court in MATIERES.items():
        prefixe = f"{BASE}::{m}::"
        for chap in sorted({n[len(prefixe):].split("::")[0] for n in noms if n.startswith(prefixe)}):
            res[f"{RACINE}::{court}::{chap}"] = f"{_q(prefixe + chap)} {VERTE} -{EXO}"
        res[f"{RACINE}::Exercices::{court}"] = f"{_q(f'{BASE}::{m}')} {VERTE} {EXO}"
    return res


def construire(col):
    """Refait tous les paquets ; renvoie {nom: nombre de cartes}."""
    decks = {d.name: d.id for d in col.decks.all_names_and_ids(include_filtered=True)}
    filtres = {n: i for n, i in decks.items() if col.decks.is_filtered(i)}
    miens = {n: i for n, i in filtres.items() if n.startswith(RACINE + "::")}
    for n, i in filtres.items():
        if n in miens or ANCIENS.fullmatch(n):
            col.sched.empty_filtered_deck(i)
    faits = {}
    for nom, recherche in voulus(decks).items():
        nb = len(col.find_cards(recherche))
        if not nb:
            continue
        p = col.sched.get_or_create_filtered_deck(miens.get(nom, 0))
        p.name = nom
        p.config.reschedule = True
        del p.config.search_terms[:]
        t = p.config.search_terms.add()
        t.search, t.limit, t.order = recherche, 9999, 6       # 6 : par date due
        col.sched.add_or_update_filtered_deck(p)
        faits[nom] = nb
    vides = [i for n, i in miens.items() if n not in faits]   # filtrés et déjà vidés ci-dessus
    if vides:
        col.decks.remove(vides)
    col.set_config(CLE_JOUR, col.sched.today)
    return faits


def a_faire(col):
    return col.get_config(CLE_JOUR, None) != col.sched.today
