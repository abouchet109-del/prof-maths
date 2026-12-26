"""Paquets filtrés du jour. Verte = révision due ; bleue = jamais vue ; en apprentissage = rouge.

- « Vertes du jour » : cours, par matière puis par chapitre ;
- « Exercices du jour » : verts, en apprentissage, bleus, par matière ;
- « Cours en apprentissage » : par matière.

Demande de l'utilisateur (26/12/2026) : refaits chaque jour, sans rien trier à la main, par matière puis par chapitre.
Ce fichier n'importe pas l'interface d'Anki : il se teste sur une copie de la collection.
Il ne crée et ne supprime que des paquets FILTRÉS : les cartes gardent leur paquet d'origine et leur planning.
"""
import re

VERTES, EXERCICES, ROUGES = "Vertes du jour", "Exercices du jour", "Cours en apprentissage"
RACINES = (VERTES, EXERCICES, ROUGES)
BASE = "tg::Maths::L3 Paris Cité"
MATIERES = {"Topologie": "Topologie", "Modélisation": "Modélisation", "Mesure et intégration": "Mesure",
            "Probabilités 5": "Probabilités"}
VERSION = 2                                  # à augmenter si les paquets changent : ils sont refaits le jour même
CLE_JOUR = "prof_maths_vertes_jour"          # dans la collection, donc synchronisé : un seul PC construit chaque jour
# Paquets verts faits à la main le 23/12 : vidés (jamais supprimés), sinon ils retiennent leurs cartes.
ANCIENS = re.compile(r"\d\d-\d\d - (vertes .+|exos verts)")
LIBRE = "-is:suspended -deck:filtered"
VERTE = f"is:due -is:learn {LIBRE}"
ROUGE = f"is:due is:learn {LIBRE}"           # pas celles dont la prochaine étape est un autre jour
BLEUE = f"is:new {LIBRE}"
EXO = '(tag:exercice or "deck:*::Exercices" or "deck:*::Exercices::*")'


def _q(nom):
    return '"deck:' + re.sub(r'([\\"*_])', r"\\\1", nom) + '"'


def voulus(noms):
    """{nom du paquet filtré: recherche}, d'après les paquets de chapitre existants."""
    res = {}
    for m, court in MATIERES.items():
        prefixe = f"{BASE}::{m}::"
        for chap in sorted({n[len(prefixe):].split("::")[0] for n in noms if n.startswith(prefixe)}):
            res[f"{VERTES}::{court}::{chap}"] = f"{_q(prefixe + chap)} {VERTE} -{EXO}"
        for couleur, etat in (("Verts", VERTE), ("En apprentissage", ROUGE), ("Bleus", BLEUE)):
            res[f"{EXERCICES}::{couleur}::{court}"] = f"{_q(f'{BASE}::{m}')} {etat} {EXO}"
        res[f"{ROUGES}::{court}"] = f"{_q(f'{BASE}::{m}')} {ROUGE} -{EXO}"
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
