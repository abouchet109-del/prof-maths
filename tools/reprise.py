"""Reprise de cours sans fin (demande du 23/12/2026) : l'utilisateur parle aussi longtemps qu'il veut, le script donne la
suite et garde ce qui a été prouvé au fur et à mesure (rien n'est perdu si la conversation est longue).

  reprise.py suite [--nb 5] [--sauf id1,id2] [--matiere M]
      notions suivantes : une ancienne pas encore tenue, une nouvelle, et ainsi de suite ; puis celles ratées aujourd'hui ;
      puis, quand tout est tenu, les plus anciennes. --sauf : déjà vues dans la conversation, pas encore notées
  reprise.py noter <id> <inconnue|recitee|fragile|tenue|reliee> --vu "ce qu'il a dit ou fait"
      [--confusion "..."] [--reparee] [--vision "ses mots"]
      preuve datée du jour dans state/comprehension.yaml ; --reparee : ses confusions ouvertes sont réparées (à froid)
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

import yaml

import etat as E
import plan as P

VERDICTS = {"inconnue": "faux", "recitee": "partiel", "fragile": "partiel", "tenue": "juste", "reliee": "juste"}


def suite(ctx, d: dt.date, nb=5, sauf=(), matiere=None) -> tuple[list[dict], dict]:
    """Les `nb` notions suivantes et le bilan de `plan.reprise_cours`."""
    q = P.reprise_cours(ctx, {"date": d, "info": P.info_seance(ctx["dispo"], d)})
    ns = [n for n in q.get("ordre") or [] if n["id"] not in set(sauf) and matiere in (None, n["matiere"])]
    return ns[:nb], q


def lignes_suite(ctx, d, nb=5, sauf=(), matiere=None) -> list[str]:
    ns, q = suite(ctx, d, nb, sauf, matiere)
    if not q:
        return ["Pas de reprise de cours réglée (state/dispo.yaml, `reprise_cours`)."]
    L = [f"Tenues : {q['tenues']}/{q['total']}. Suite :"]
    for n in ns:
        c = P._comp(ctx).get(n["id"]) or {}
        L.append(f"- {n['id']} · {q['statuts'][n['id']]} · {P.NOMS[n['matiere']]} · {n['titre']} · {P._ref(n)}"
                 + (" · (démo)" if n["id"] in q["avec_demo"] else "") + (f" · niveau {c['niveau']}" if c.get("niveau") else ""))
        L += [f"    confusion ouverte : {x['texte']}" for x in P._ouvertes(c)]
    return L + ([] if ns else ["- (aucune notion)"])


def noter(chemin: Path, notions, i, niveau, vu, d: dt.date, confusion=None, reparee=False, vision=None) -> dict:
    """Ajoute une preuve et fixe le niveau ; ValueError si les règles de docs/FORMATS.md sont violées."""
    if i not in notions:
        raise ValueError(f"notion inconnue : {i}")
    if not vu.strip() or len(vu) > 160:
        raise ValueError("--vu : une ligne, 160 caractères au plus")
    texte = chemin.read_text(encoding="utf-8")
    pos = texte.index("notions:\n")
    data = yaml.safe_load(texte[pos:])
    c = data["notions"].setdefault(i, {"niveau": niveau, "vision": vision or vu, "liens": [], "liens_manquants": [],
                                       "confusions": [], "preuves": [], "maj": str(d)})
    conf = c["confusions"] = c.get("confusions") or []
    if reparee:
        for x in conf:
            x["statut"] = "reparee"
    if confusion:
        conf.append({"date": str(d), "texte": confusion, "statut": "ouverte"})
    while len(conf) > 8:           # les plus anciennes réparées d'abord
        conf.remove(next((x for x in conf if x["statut"] == "reparee"), conf[0]))
    ouvertes = [x["texte"] for x in conf if x["statut"] == "ouverte"]
    if niveau in ("tenue", "reliee") and ouvertes:
        raise ValueError(f"{niveau} impossible, confusion ouverte (--reparee si elle l'est) : " + " ; ".join(ouvertes))
    if niveau == "reliee" and not c.get("liens"):
        raise ValueError("reliee : il faut un lien (`liens`), à écrire au debrief ; noter `tenue`")
    c["preuves"] = ((c.get("preuves") or []) + [{"date": str(d), "source": "cours", "verdict": VERDICTS[niveau],
                                                 "extrait": vu}])[-6:]
    c.update(niveau=niveau, maj=str(d))
    if vision:
        c["vision"] = vision
    chemin.write_text(texte[:pos] + yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000),
                      encoding="utf-8", newline="\n")
    return c


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("suite")
    s.add_argument("--nb", type=int, default=5)
    s.add_argument("--sauf", default="")
    s.add_argument("--matiere", choices=E.MATIERES)
    n = sp.add_parser("noter")
    n.add_argument("id")
    n.add_argument("niveau", choices=list(VERDICTS))
    n.add_argument("--vu", required=True)
    n.add_argument("--confusion")
    n.add_argument("--reparee", action="store_true")
    n.add_argument("--vision")
    a = p.parse_args()
    d = dt.date.today()
    if a.cmd == "suite":
        print("\n".join(lignes_suite(P.contexte(), d, a.nb, [x for x in a.sauf.split(",") if x], a.matiere)))
        return
    try:
        noter(E.RACINE / "state" / "comprehension.yaml", E.charger_notions(E.RACINE), a.id, a.niveau, a.vu, d,
              a.confusion, a.reparee, a.vision)
    except ValueError as ex:
        sys.exit(f"Rien d'écrit : {ex}")
    print(f"{a.id} : {a.niveau}")


if __name__ == "__main__":
    main()
