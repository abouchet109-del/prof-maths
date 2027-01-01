"""Construit le paquet Anki des cartes jamais exportées (inspiré de l'archi ML, adapté ici).

Usage (depuis la racine du projet) :
    python -I tools/anki.py [--dry-run] [--priorite-max N] [--reexporter ID,ID] [--relues ID,ID]

Circuit à sens unique : les cartes sources sont dans `matieres/*/cartes.yaml`. Seules celles
absentes de `anki/registre.csv` sont exportées, dans `anki/paquets/prof-maths-AAAA-MM-JJ.apkg`
(non versionné). Le registre est ensuite complété. Une carte déjà importée n'est jamais
réécrasée : Anki est maître des cartes importées.

Relecture (demande de l'utilisateur, 27/12/2026) : une nouvelle carte d'exercice ne part que relue par la session de
suivi (Opus). Sans le champ `relue`, elle est mise en attente et signalée ; `--relues` l'écrit, puis exporte. Procédure :
skill `debrief`, « Relire les cartes d'exercices ».

Règles figées (ne jamais les modifier, sinon Anki ignore les mises à jour) :
  - type de note `Prof-maths (v1)`, identifiant 1830000001, champs Id/Recto/Verso/Source ;
    distinct de celui de l'archi ML (1730000001) ;
  - GUID = genanki.guid_for("prof-maths", <id de la carte>) ;
  - paquet `tg::Maths::L3 Paris Cité::<Matière>::<chapitre>::Cours`, identifiant dérivé d'un hash du nom ;
    les cartes d'exercices (tag `exercice`) vont dans le sous-paquet `...::<chapitre>::Exercices`
    (sous-paquets séparés depuis le 09/11/2026 : réviser le cours seul, sans exercices) ;
  - étiquettes : prof-maths, matière, priorite-N, puis les tags de la carte.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import re
import sys
from pathlib import Path

import genanki
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mise_en_forme import correction  # noqa: E402

RACINE = Path(__file__).resolve().parents[1]
MODEL_ID = 1830000001
MODEL_NAME = "Prof-maths (v1)"
GUID_NAMESPACE = "prof-maths"
FIELDS = ["Id", "Recto", "Verso", "Source"]
QFMT = "{{Recto}}"
AFMT = "{{FrontSide}}<hr id=answer>{{Verso}}<div class=source>{{Source}}</div>"
CSS = """\
.card { font-family: Arial, Helvetica, sans-serif; font-size: 20px; line-height: 1.45;
        text-align: left; color: #1a1a1a; background-color: #ffffff; }
.source { font-size: 12px; color: #888888; margin-top: 1.2em; }
"""
MATIERES = {"topologie": "Topologie", "mesure": "Mesure et intégration",
            "modelisation": "Modélisation", "proba": "Probabilités 5"}
REGISTRE = RACINE / "anki" / "registre.csv"
PAQUETS = RACINE / "anki" / "paquets"


def modele() -> genanki.Model:
    return genanki.Model(MODEL_ID, MODEL_NAME, fields=[{"name": n} for n in FIELDS],
                         templates=[{"name": "Carte 1", "qfmt": QFMT, "afmt": AFMT}],
                         css=CSS, sort_field_index=1)


def nom_chapitre(matiere: str, chapitre: str) -> str:
    chapitre = re.sub(r"[:$]", "", chapitre or "Divers").strip()
    return f"tg::Maths::L3 Paris Cité::{MATIERES[matiere]}::{chapitre}"


def nom_paquet(matiere: str, chapitre: str, exercice: bool = False) -> str:
    """Sous-paquet `::Cours` ou `::Exercices` du chapitre : jamais le paquet du chapitre lui-même."""
    return nom_chapitre(matiere, chapitre) + ("::Exercices" if exercice else "::Cours")


def deck_id(nom: str) -> int:
    h = int(hashlib.sha256(nom.encode("utf-8")).hexdigest()[:8], 16)
    return (1 << 30) | (h & ((1 << 30) - 1))


# Une vraie balise : nom connu, puis espace, « / » ou « > », et un « > » avant tout antislash. « \(a<b\) » n'en est
# pas une : « <b » suivi de « \) » masquait tout le texte jusqu'au prochain « > » (bug vu le 01/12/2026, mod-a-080-9).
BALISE = re.compile(r"<(?!/?(?:br|b|i|u|em|strong|code|pre|sup|sub|div|span|ul|ol|li|p|hr)(?=[\s/>])[^<>\x5c]*>)", re.I)


def html(texte: str) -> str:
    """Un « < » mathématique (u_n<1) serait lu comme une balise et masquerait la suite."""
    return BALISE.sub("&lt;", texte)


def verso(carte: dict) -> str:
    """Le verso tel qu'il part dans Anki : une correction d'exercice est mise en page, une carte de cours reste telle quelle."""
    return correction(carte["verso"]) if "exercice" in (carte.get("tags") or []) else carte["verso"]


def etiquette(texte: str) -> str:
    return re.sub(r"[^\w.\-]", "_", str(texte).strip())


def charger() -> list[dict]:
    cartes, vus = [], set()
    for m in MATIERES:
        chemin = RACINE / "matieres" / m / "cartes.yaml"
        if not chemin.exists():
            continue
        for c in yaml.safe_load(chemin.read_text(encoding="utf-8")) or []:
            for cle in ("id", "recto", "verso", "source"):
                if not str(c.get(cle) or "").strip():
                    raise SystemExit(f"{m} : carte {c.get('id')} sans `{cle}`")
            if c["id"] in vus:
                raise SystemExit(f"identifiant en double : {c['id']}")
            vus.add(c["id"])
            cartes.append({**c, "matiere": m})
    return cartes


def exportees() -> set[str]:
    if not REGISTRE.exists():
        return set()
    lignes = REGISTRE.read_text(encoding="utf-8").splitlines()[1:]
    return {l.split(";")[0] for l in lignes if l.strip()}


def en_attente(cartes, deja) -> list[str]:
    """Nouvelles cartes d'exercices pas encore relues : elles ne partent pas vers Anki."""
    return [c["id"] for c in cartes if "exercice" in (c.get("tags") or []) and c["id"] not in deja and not c.get("relue")]


def marquer_relues(ids, racine=RACINE, jour=None) -> None:
    """Écrit `relue: <date>` sous le champ `exercice` de chaque carte ; SystemExit si une carte n'est pas trouvée."""
    reste = set(ids)
    for chemin in sorted((racine / "matieres").glob("*/cartes.yaml")):
        texte = chemin.read_bytes().decode("utf-8")
        for i in sorted(reste):
            neuf, n = re.subn(rf"(?m)^(- id: {re.escape(i)}\r?\n  exercice: [^\r\n]+)(\r?\n)(?:  relue: [^\r\n]*\r?\n)?",
                              rf"\g<1>\g<2>  relue: '{jour or dt.date.today()}'\g<2>", texte)
            if n:
                texte = neuf
                reste.discard(i)
        if texte.encode("utf-8") != chemin.read_bytes():
            chemin.write_bytes(texte.encode("utf-8"))
    if reste:
        raise SystemExit(f"cartes d'exercices introuvables : {', '.join(sorted(reste))}")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--priorite-max", type=int, default=3)
    p.add_argument("--reexporter", default="")
    p.add_argument("--relues", default="", help="cartes d'exercices relues : à marquer, puis à exporter")
    a = p.parse_args()

    if a.relues and not a.dry_run:
        marquer_relues([i for i in a.relues.split(",") if i])
    deja, cartes = exportees(), charger()
    redemandees = {i for i in a.reexporter.split(",") if i}
    attente = set(en_attente(cartes, deja))
    if attente:
        print(f"{len(attente)} cartes d'exercices attendent la relecture, pas exportées : {', '.join(sorted(attente))}")
        print("  Les envoyer à la session de suivi (skill debrief, « Relire les cartes d'exercices »).")
    selection = [c for c in cartes if c["id"] not in attente
                 and ((c["id"] not in deja and int(c.get("priorite") or 3) <= a.priorite_max) or c["id"] in redemandees)]
    if not selection:
        print("Aucune carte à exporter.")
        return 0

    decks: dict[str, genanki.Deck] = {}
    m = modele()
    for c in selection:
        nom = nom_paquet(c["matiere"], c.get("chapitre"), "exercice" in (c.get("tags") or []))
        decks.setdefault(nom, genanki.Deck(deck_id(nom), nom))
        tags = ["prof-maths", c["matiere"], f"priorite-{c.get('priorite') or 3}",
                *[etiquette(t) for t in c.get("tags") or []]]
        decks[nom].add_note(genanki.Note(model=m, fields=[c["id"], html(c["recto"]), html(verso(c)), html(c["source"])],
                                         tags=tags, guid=genanki.guid_for(GUID_NAMESPACE, c["id"])))
    for nom, d in sorted(decks.items()):
        print(f"  {len(d.notes):4} {nom}")
    print(f"{len(selection)} cartes dans {len(decks)} sous-paquets")
    if a.dry_run:
        print("[dry-run] rien n'a été écrit")
        return 0

    jour = dt.date.today().isoformat()
    PAQUETS.mkdir(parents=True, exist_ok=True)
    nom, n = f"prof-maths-{jour}.apkg", 1
    while (PAQUETS / nom).exists():
        n += 1
        nom = f"prof-maths-{jour}-{n}.apkg"
    genanki.Package(list(decks.values())).write_to_file(str(PAQUETS / nom))
    neuf = not REGISTRE.exists()
    with REGISTRE.open("a", encoding="utf-8", newline="\n") as f:
        if neuf:
            f.write("id;date;paquet\n")
        f.writelines(f"{c['id']};{jour};{nom}\n" for c in selection)
    print(f"Paquet écrit : {(PAQUETS / nom).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
