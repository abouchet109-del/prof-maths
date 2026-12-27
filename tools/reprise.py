"""Reprise de cours sans fin (demande du 23/12/2026) : l'utilisateur parle aussi longtemps qu'il veut, le script donne la
suite et garde ce qui a été prouvé au fur et à mesure (rien n'est perdu si la conversation est longue).

  reprise.py suite [--nb 5] [--sauf id1,id2] [--matiere M]
      notions suivantes : jamais vues et vues pas encore tenues, au prorata de ce qui reste ; puis celles ratées aujourd'hui ;
      puis, quand tout est tenu, les plus anciennes. --sauf : déjà vues dans la conversation, pas encore notées
  reprise.py bord
      où en est la journée (cours posé et restant, points, exercices) et les règles de la séance : à relire au début, après un
      résumé de la conversation, et quand il demande où il en est
  reprise.py noter <id> <inconnue|recitee|fragile|tenue|reliee> --vu "ce qu'il a dit ou fait"
      [--confusion "..."] [--reparee] [--vision "ses mots"] [--exercice <id>]
      [--couvre id1,id2]     les morceaux de la même question qu'il a aussi montrés ; `tenue` : la question ne l'est que si
      tous ses morceaux le sont, le script dit ceux qui manquent
      preuve datée du jour dans state/comprehension.yaml ; --reparee : ses confusions ouvertes sont réparées (à froid) ;
      --exercice : c'est un exercice qui l'a montré ; avec --confusion, la notion passe en premier à la séance suivante
  reprise.py annexe <id> <juste|partiel|faux> --vu "..." [--confusion "..."]
      notion utilisée ou ratée en passant, dans une réponse sur une autre (26/12/2026, toutes les 5 réponses) : elle reste
      à poser, ne compte ni dans la part du jour ni dans le taux de réussite ; `juste` ne monte jamais un niveau, un raté
      fait redescendre une notion tenue à `fragile`

Points de méthode ratés en exercice, qui ne sont pas dans le cours (state/points.yaml, 25/12/2026), après le cours :
  reprise.py points [--tous]                  ceux à poser aujourd'hui ; --tous : la liste entière avec l'avancement
  reprise.py points --suite [--nb 5] [--sauf pt-001,pt-002]      sans fin, jusqu'à ce qu'il dise stop : relancer après
      chaque lot ; --sauf : posés dans le lot d'avant (ignoré s'il ne reste qu'eux)
  reprise.py point-ajouter <exercice> "<point>" [--question Q2]
  reprise.py point-noter <id> <juste|partiel|faux> --vu "ce qu'il a dit" [--aide]
      `juste` sans aide, un autre jour que le dernier raté : le point est acquis et ne revient plus
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

import yaml

import etat as E
import plan as P

ENTETE_POINTS = """# Points de méthode ratés en exercice et absents du cours, reposés à froid APRÈS le cours du jour (25/12/2026).
# Écrit par `tools/reprise.py point-ajouter` et `point-noter`, jamais à la main. Une incompréhension du cours n'est pas
# ici : elle va dans `confusions` de state/comprehension.yaml. Format : docs/FORMATS.md, « Points de méthode ».
"""
# 26/12/2026 (demandes de l'utilisateur, « que ce soit là tout le temps ») : le mémo des règles de la séance, affiché par `suite`
# (à chaque lot de 5) et par `bord`, car elles s'oublient dans une longue conversation. Le détail : skill seance, §3.
MEMO = [
    "Règles, à appliquer à chaque lot de 5 réponses :",
    "1. Relire ses 5 dernières réponses. `noter` les notions posées ; `annexe <id> <juste|partiel|faux> --vu \"…\"` pour toutes les "
    "autres dont il a parlé, même hors du plan du jour, avec ce qu'il en a compris.",
    "2. Trois réponses de lui au plus par notion, démo comprise, puis la suivante. Une seule question à froid : la notion avec ses mots "
    "et le piège (sa confusion ouverte s'il y en a une ; juste : --reparee). Pas tous les morceaux, seulement ce qui montre s'il a "
    "compris. Démo : l'idée clé et le plan.",
    "3. Petite erreur ou lapsus à l'oral, notion posée ou en passant, cours ou correction d'exercice : « tu as dit ça : pourquoi ça, "
    "et pas ça ? », sans dire lequel est juste. Sa réponse tranche : bien réexpliqué, `tenue` (`fragile` s'il préfère), sans "
    "confusion ; mal réexpliqué, règle 4.",
    "4. Erreur de fond ou « je ne sais pas » : l'idée clé en 2 à 4 lignes, une seule question de contrôle (pourquoi sa réponse ne marchait "
    "pas, ou un cas minuscule), `fragile` avec sa confusion, notion suivante. Pas de deuxième relance, sauf s'il demande de creuser.",
    "5. « Mets-la en tenue » : le faire (la question 3 d'abord, s'il y a eu une erreur). Continuer sans fin, même au-delà de la part du "
    "jour, jusqu'à ce qu'il dise stop ou « exos »."]
VERDICTS = {"inconnue": "faux", "recitee": "partiel", "fragile": "partiel", "tenue": "juste", "reliee": "juste"}


def suite(ctx, d: dt.date, nb=5, sauf=(), matiere=None) -> tuple[list[dict], dict]:
    """Les `nb` notions suivantes et le bilan de `plan.reprise_cours`."""
    q = P.reprise_cours(ctx, {"date": d, "info": P.info_seance(ctx["dispo"], d)})
    ns = [n for n in q.get("ordre") or [] if n["id"] not in set(sauf) and matiere in (None, n["matiere"])]
    return ns[:nb], q


def ligne_cours(q) -> str:
    """Le seul compte à donner : ce qui a été posé aujourd'hui, prévu ou non, et ce qui reste de la part du jour."""
    reste = len(q["notions"])
    return (f"Cours du jour : {q['faites']} notions posées, " + (f"{reste} encore prévues" if reste else
            "part du jour finie (le lui dire une fois, en une ligne, puis continuer)") + f". Tenues : {q['tenues']}/{q['total']}.")


def lignes_bord(ctx, d) -> list[str]:
    """26/12/2026 (demande de l'utilisateur) : la séance avait compté d'après la liste du matin (9 au lieu de 4)."""
    _, q = suite(ctx, d, 0)
    L = [x for x in (P.journee_type(ctx["dispo"], d), ligne_cours(q) if q else "") if x]
    L.append(f"Points de méthode, après le cours : {len(P.points_du_jour(ctx, d))} prévus.")
    now = ctx.get("now") or ""                      # le dernier plan écrit (state/seance.yaml garde ceux remplacés dans la journée)
    prevus = re.findall(r"^- \[.\] `([\w-]+)`", now, re.M) if str(d) in now.split("\n", 1)[0] else []
    faits = {r["exercice"] for r in ctx["resultats"] if str(r["date"]) >= str(d)}
    exos = {e["id"]: e for e in ctx["exercices"]}
    reste = [exos[i] for i in prevus if i not in faits and i in exos]
    L.append(f"Exercices : {len(faits)} enregistrés aujourd'hui, {len(reste)} du plan à faire ({sum(e['temps_min'] for e in reste)} min)"
             + (" : " + ", ".join(f"`{e['id']}`" for e in reste) if reste else "") + "."
             if prevus else "Exercices : pas encore de plan pour aujourd'hui (`plan.py seance`).")
    return L + MEMO


def lignes_suite(ctx, d, nb=5, sauf=(), matiere=None) -> list[str]:
    ns, q = suite(ctx, d, nb, sauf, matiere)
    if not q:
        return ["Pas de reprise de cours réglée (state/dispo.yaml, `reprise_cours`)."]
    L = [ligne_cours(q), "Suite :"]
    tenus = {h for h, s in q["statuts"].items() if s == "tenue, à rafraîchir"}
    for n in ns:
        c = P._comp(ctx).get(n["id"]) or {}
        L.append(f"- {n['id']} · {q['statuts'][n['id']]} · {P.NOMS[n['matiere']]} · {n['titre']} · {P._ref(n)}"
                 + (" · (démo)" if n["id"] in q["avec_demo"] else "") + (f" · niveau {c['niveau']}" if c.get("niveau") else "")
                 + (" · déjà tenue, poser seulement la suite" if c.get("niveau") in ("tenue", "reliee") and n["id"] not in tenus else ""))
        for i in q["groupes"][n["id"]]:
            if i != n["id"]:
                niveau = (P._comp(ctx).get(i) or {}).get("niveau")
                L.append(f"    même question : {i} {ctx['notions'][i]['titre']}"
                         + (" · déjà tenue, ne pas la redemander" if niveau in ("tenue", "reliee") else ""))
        L += [f"    confusion ouverte : {x['texte']}" for i in q["groupes"][n["id"]] for x in P._ouvertes(P._comp(ctx).get(i) or {})]
        L += [f"    en passant le {p['date']} ({p['verdict']}) : {p['extrait']}" for i in q["groupes"][n["id"]]
              for p in (P._comp(ctx).get(i) or {}).get("preuves") or [] if p.get("source") == "annexe"]
    return L + (MEMO if ns else ["- (aucune notion)"])


def _six_dernieres(preuves) -> list[dict]:
    """Six preuves au plus ; les plus anciennes notées en passant partent d'abord, jamais une vraie question avant elles."""
    preuves = list(preuves)
    while len(preuves) > 6:
        preuves.remove(next((p for p in preuves if p.get("source") == "annexe"), preuves[0]))
    return preuves


def noter_annexe(chemin: Path, ctx, i, verdict, vu, d: dt.date, confusion=None) -> dict:
    """26/12/2026 (demande de l'utilisateur) : notion utilisée ou ratée en passant. Écrite sur la jumelle déjà suivie."""
    if i not in ctx["notions"]:
        raise ValueError(f"notion inconnue : {i}")
    if not vu.strip() or len(vu) > 160:
        raise ValueError("--vu : une ligne, 160 caractères au plus")
    if confusion and verdict == "juste":
        raise ValueError("une confusion : verdict partiel ou faux")
    texte = chemin.read_text(encoding="utf-8")
    pos = texte.index("notions:\n")
    data = yaml.safe_load(texte[pos:])
    i = (P._comp({**ctx, "comprehension": data}).get(i) or {}).get("via", i)
    c = data["notions"].setdefault(i, {"niveau": "inconnue" if verdict == "faux" else "fragile", "vision": vu, "liens": [],
                                       "liens_manquants": [], "confusions": [], "preuves": []})
    if verdict != "juste" and c["niveau"] in ("tenue", "reliee"):
        c["niveau"] = "fragile"
    if confusion:
        c["confusions"] = ((c.get("confusions") or []) + [{"date": str(d), "texte": confusion, "statut": "ouverte"}])[-8:]
    c["preuves"] = _six_dernieres((c.get("preuves") or []) + [{"date": str(d), "source": "annexe", "verdict": verdict, "extrait": vu}])
    c["maj"] = str(d)
    chemin.write_text(texte[:pos] + yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000),
                      encoding="utf-8", newline="\n")
    return {**c, "id": i}


def noter(chemin: Path, notions, i, niveau, vu, d: dt.date, confusion=None, reparee=False, vision=None,
           exercice=None) -> dict:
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
    c["preuves"] = _six_dernieres((c.get("preuves") or []) + [{"date": str(d), "source": "exercice" if exercice else "cours",
                                                 **({"exercice": exercice} if exercice else {}),
                                                 "verdict": VERDICTS[niveau], "extrait": vu}])
    c.update(niveau=niveau, maj=str(d))
    if vision:
        c["vision"] = vision
    chemin.write_text(texte[:pos] + yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000),
                      encoding="utf-8", newline="\n")
    return c


def noter_groupe(chemin: Path, ctx, i, niveau, vu, d: dt.date, confusion=None, reparee=False, vision=None, exercice=None,
                 couvre=()) -> list[str]:
    """`noter`, plus les morceaux de la même question vraiment vérifiés (`couvre`). Renvoie les morceaux encore à vérifier."""
    ms = next((g for g in P.groupes_notions(ctx["notions"], list(ctx["notions"])).values() if i in g), [i])
    if mauvais := [j for j in couvre if j not in ms]:
        raise ValueError(f"--couvre : pas dans la même question que {i} : {', '.join(mauvais)}")
    noter(chemin, ctx["notions"], i, niveau, vu, d, confusion, reparee, vision, exercice)
    for j in couvre:
        if j != i:
            noter(chemin, ctx["notions"], j, niveau, vu, d, reparee=reparee, exercice=exercice)
    comp = P._comp({**ctx, "comprehension": E.charger_yaml(chemin, {})})
    return [] if niveau not in ("tenue", "reliee") else [
        j for j in ms if not P.est_prerequis(ctx["notions"][j]) and ctx["notions"][j].get("chapitre")
        and P._dans_limite(P._sc_notion(ctx["notions"][j]), (ctx.get("avancement") or {}).get(ctx["notions"][j]["matiere"]))
        and (comp.get(j) or {}).get("niveau") not in ("tenue", "reliee")]


def ajouter_point(chemin: Path, exos, exercice, texte, d: dt.date, question=None) -> dict:
    """Nouveau point `ouvert` ; ValueError si l'exercice est inconnu ou le point déjà noté pour cette question."""
    if exercice not in exos:
        raise ValueError(f"exercice inconnu : {exercice}")
    if not texte.strip() or len(texte) > 160:
        raise ValueError("point : une ligne, 160 caractères au plus")
    pts = E.charger_yaml(chemin, []) or []
    if any(p["exercice"] == exercice and p["point"] == texte for p in pts):
        raise ValueError("ce point est déjà noté")
    p = {"id": f"pt-{max((int(x['id'][3:]) for x in pts), default=0) + 1:03d}", "exercice": exercice,
         "matiere": exos[exercice]["matiere"], **({"question": question} if question else {}), "point": texte,
         "cree": str(d), "statut": "ouvert", "essais": []}
    _ecrire_points(chemin, pts + [p])
    return p


def noter_point(chemin: Path, i, verdict, vu, d: dt.date, aide=False) -> dict:
    """Ajoute un essai. Acquis seulement à froid : `juste`, sans aide, et ni créé ni raté le jour même."""
    pts = E.charger_yaml(chemin, []) or []
    p = next((x for x in pts if x["id"] == i), None)
    if p is None:
        raise ValueError(f"point inconnu : {i}")
    if not vu.strip() or len(vu) > 160:
        raise ValueError("--vu : une ligne, 160 caractères au plus")
    if aide and verdict == "juste":
        verdict = "partiel"
    froid = str(p["cree"]) < str(d) and not any(str(x["date"]) == str(d) for x in p["essais"])
    p["essais"].append({"date": str(d), "verdict": verdict, "extrait": vu})
    if verdict != "juste":
        p["statut"] = "ouvert"
    elif froid:
        p["statut"] = "acquis"
    _ecrire_points(chemin, pts)
    return p


def _ecrire_points(chemin: Path, pts):
    chemin.write_text(ENTETE_POINTS + yaml.safe_dump(pts, allow_unicode=True, sort_keys=False, width=1000),
                      encoding="utf-8", newline="\n")


def lignes_points(ctx, d: dt.date, tous=False, sans_fin=False, nb=5, sauf=()) -> list[str]:
    pts = ctx.get("points") or []
    choix = pts if tous else P.points_du_jour(ctx, d)
    if sans_fin:
        file = P.points_sans_fin(ctx, d)
        choix = ([p for p in file if p["id"] not in set(sauf)] or file)[:nb]
    acquis = sum(p["statut"] == "acquis" for p in pts)
    return [f"Points de méthode : {acquis} acquis sur {len(pts)}."] + [
        f"- {p['id']} · {P.NOMS[p['matiere']]} · {p['exercice']}{' ' + p['question'] if p.get('question') else ''} · "
        f"{p['point']} · {p['statut']}, {len(p['essais'])} essai(s)"
        + (f", dernier : {p['essais'][-1]['verdict']} le {p['essais'][-1]['date']}" if p["essais"] else "")
        for p in choix] + ([] if choix else ["- (aucun à poser aujourd'hui)"]) + (
        ["Un cas nouveau à chaque fois, jamais l'énoncé de l'exercice ni une question déjà posée. Noter chaque réponse "
         "(`point-noter`), puis relancer `points --suite --sauf <ceux du lot>` sans demander s'il continue : lui seul dit stop."]
        if sans_fin and choix else [] if tous else ["S'il veut continuer après ceux-là : `points --suite` (sans fin)."])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("suite")
    s.add_argument("--nb", type=int, default=5)
    s.add_argument("--sauf", default="")
    s.add_argument("--matiere", choices=E.MATIERES)
    sp.add_parser("bord")
    n = sp.add_parser("noter")
    n.add_argument("id")
    n.add_argument("niveau", choices=list(VERDICTS))
    n.add_argument("--vu", required=True)
    n.add_argument("--confusion")
    n.add_argument("--reparee", action="store_true")
    n.add_argument("--vision")
    n.add_argument("--exercice")
    n.add_argument("--couvre", default="")
    an = sp.add_parser("annexe")
    an.add_argument("id")
    an.add_argument("verdict", choices=["juste", "partiel", "faux"])
    an.add_argument("--vu", required=True)
    an.add_argument("--confusion")
    t = sp.add_parser("points")
    t.add_argument("--tous", action="store_true")
    t.add_argument("--suite", action="store_true")
    t.add_argument("--nb", type=int, default=5)
    t.add_argument("--sauf", default="")
    aj = sp.add_parser("point-ajouter")
    aj.add_argument("exercice")
    aj.add_argument("point")
    aj.add_argument("--question")
    no = sp.add_parser("point-noter")
    no.add_argument("id")
    no.add_argument("verdict", choices=["juste", "partiel", "faux"])
    no.add_argument("--vu", required=True)
    no.add_argument("--aide", action="store_true")
    a = p.parse_args()
    d = dt.date.today()
    if a.cmd.startswith("point"):
        chemin = E.RACINE / "state" / "points.yaml"
        if a.cmd == "points":
            print("\n".join(lignes_points(P.contexte(), d, a.tous, a.suite, a.nb, [x for x in a.sauf.split(",") if x])))
            return
        try:
            if a.cmd == "point-ajouter":
                pt = ajouter_point(chemin, {e["id"]: e for e in E.charger_exercices(E.RACINE)}, a.exercice, a.point, d,
                                   a.question)
            else:
                pt = noter_point(chemin, a.id, a.verdict, a.vu, d, a.aide)
        except ValueError as ex:
            sys.exit(f"Rien d'écrit : {ex}")
        print(f"{pt['id']} : {pt['statut']}")
        return
    if a.cmd == "annexe":
        try:
            c = noter_annexe(E.RACINE / "state" / "comprehension.yaml", P.contexte(), a.id, a.verdict, a.vu, d, a.confusion)
        except ValueError as ex:
            sys.exit(f"Rien d'écrit : {ex}")
        print(f"{c['id']} : {a.verdict} en passant, niveau {c['niveau']}")
        return
    if a.cmd == "bord":
        print("\n".join(lignes_bord({**P.contexte(), "now": (E.RACINE / "NOW.md").read_text(encoding="utf-8")}, d)))
        return
    if a.cmd == "suite":
        print("\n".join(lignes_suite(P.contexte(), d, a.nb, [x for x in a.sauf.split(",") if x], a.matiere)))
        return
    if a.exercice and a.exercice not in {e["id"] for e in E.charger_exercices(E.RACINE)}:
        sys.exit(f"Rien d'écrit : exercice inconnu : {a.exercice}")
    try:
        ctx = P.contexte()
        manque = noter_groupe(E.RACINE / "state" / "comprehension.yaml", ctx, a.id, a.niveau, a.vu, d, a.confusion, a.reparee,
                              a.vision, a.exercice, [x for x in a.couvre.split(",") if x])
    except ValueError as ex:
        sys.exit(f"Rien d'écrit : {ex}")
    print(f"{a.id} : {a.niveau}")
    if manque:
        print("La question n'est pas encore tenue, à vérifier aussi (puis --couvre) : "
              + " ; ".join(f"{j} {ctx['notions'][j]['titre']}" for j in manque))


if __name__ == "__main__":
    main()
