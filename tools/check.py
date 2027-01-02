"""Valide les YAML de state/ et matieres/ ; code de sortie 1 en cas d'erreur."""
from __future__ import annotations

import datetime as dt
import re
import sys

import yaml

import etat as E

CHAMPS_EXERCICE = ["id", "titre", "sources", "annale_prioritaire", "temps_min", "importance", "sous_chapitre"]


NIVEAUX_COMPREHENSION = ["inconnue", "recitee", "fragile", "tenue", "reliee"]


def _date_valide(x) -> bool:
    """Date AAAA-MM-JJ valide (objet date YAML ou chaîne), pas un datetime."""
    if type(x) is dt.date:
        return True
    if isinstance(x, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", x):
        try:
            dt.date.fromisoformat(x)
            return True
        except ValueError:
            return False
    return False


def verifier_comprehension(data, notions, exos, aujourdhui=None) -> list[str]:
    """Contrôle de state/comprehension.yaml (format : docs/FORMATS.md, « Modèle de compréhension »)."""
    if data is None:
        return []     # fichier absent
    aujourdhui = aujourdhui or dt.date.today()
    erreurs = []
    if not isinstance(data, dict) or set(data) != {"notions", "style"}:
        return ["comprehension.yaml : la racine doit avoir exactement `notions` et `style`"]
    if not isinstance(data["notions"], dict):
        return ["comprehension.yaml : `notions` doit être un dictionnaire"]
    st = data["style"]
    if not isinstance(st, list) or len(st) > 6 or not all(isinstance(x, str) for x in st):
        erreurs.append("comprehension.yaml : `style` doit être une liste de 6 chaînes au plus")

    def date(x, ou):
        if not _date_valide(x):
            erreurs.append(f"{ou} : date invalide ({x!r}, AAAA-MM-JJ attendu)")
        elif E.en_date(x) > aujourdhui:
            erreurs.append(f"{ou} : date dans le futur ({x})")

    for k, c in data["notions"].items():
        ou = f"comprehension {k}"
        if k not in notions:
            erreurs.append(f"{ou} : notion inconnue")
        if not isinstance(c, dict):
            erreurs.append(f"{ou} : entrée invalide")
            continue
        if c.get("niveau") not in NIVEAUX_COMPREHENSION:
            erreurs.append(f"{ou} : niveau invalide ({c.get('niveau')})")
        date(c.get("maj"), f"{ou} maj")
        for cle in ("liens", "liens_manquants"):
            for x in c.get(cle) or []:
                v = x.get("vers") if isinstance(x, dict) else None
                if v not in notions:
                    erreurs.append(f"{ou} {cle} : notion inconnue ({v})")
                elif v == k:
                    erreurs.append(f"{ou} {cle} : `vers` égal à la notion elle-même")
        confusions, preuves = c.get("confusions") or [], c.get("preuves") or []
        if len(confusions) > 8:
            erreurs.append(f"{ou} : plus de 8 confusions ({len(confusions)})")
        if len(preuves) > 6:
            erreurs.append(f"{ou} : plus de 6 preuves ({len(preuves)})")
        if not all(isinstance(x, dict) for x in confusions + preuves):
            erreurs.append(f"{ou} : confusions et preuves doivent être des dictionnaires")
            continue
        for x in confusions:
            date(x.get("date"), f"{ou} confusion")
            if x.get("statut") not in ("ouverte", "reparee"):
                erreurs.append(f"{ou} confusion : statut invalide ({x.get('statut')})")
        for x in preuves:
            date(x.get("date"), f"{ou} preuve")
            if x.get("source") not in ("cours", "exercice", "question", "annexe"):
                erreurs.append(f"{ou} preuve : source invalide ({x.get('source')})")
            if x.get("verdict") not in ("juste", "partiel", "faux"):
                erreurs.append(f"{ou} preuve : verdict invalide ({x.get('verdict')})")
            if x.get("exercice") is not None and x["exercice"] not in exos:
                erreurs.append(f"{ou} preuve : exercice inconnu ({x['exercice']})")
            if len(str(x.get("extrait") or "")) > 160:
                erreurs.append(f"{ou} preuve : extrait de plus de 160 caractères")
        if c.get("niveau") in ("tenue", "reliee") and any(x.get("statut") == "ouverte" for x in confusions):
            erreurs.append(f"{ou} : niveau {c['niveau']} avec une confusion ouverte")
        if c.get("niveau") == "reliee" and not c.get("liens"):
            erreurs.append(f"{ou} : niveau reliee sans `liens`")
    return erreurs


def verifier_points(data, exos) -> list[str]:
    """`state/points.yaml` (25/12/2026) : points de méthode, écrits par `tools/reprise.py`."""
    if not isinstance(data or [], list) or not all(isinstance(p, dict) for p in data or []):
        return ["points.yaml : liste d'entrées attendue"]
    erreurs, vus = [], set()
    for p in data or []:
        ou = f"points.yaml {p.get('id')}"
        if not re.fullmatch(r"pt-\d{3,}", str(p.get("id"))) or p.get("id") in vus:
            erreurs.append(f"{ou} : id invalide ou en double")
        vus.add(p.get("id"))
        if (exos.get(p.get("exercice")) or {}).get("matiere", "?") != p.get("matiere"):
            erreurs.append(f"{ou} : exercice inconnu ou d'une autre matière ({p.get('exercice')})")
        if p.get("statut") not in ("ouvert", "acquis") or not p.get("point") or not _date_valide(p.get("cree")):
            erreurs.append(f"{ou} : statut, point ou date de création invalide")
        essais = p.get("essais")
        if not isinstance(essais, list) or not all(isinstance(x, dict) and _date_valide(x.get("date")) and x.get("verdict") in (
                "juste", "partiel", "faux") for x in essais):
            erreurs.append(f"{ou} : essais invalides")
        elif p.get("statut") == "acquis" and (not essais or essais[-1]["verdict"] != "juste"):
            erreurs.append(f"{ou} : acquis sans un dernier essai juste")
    return erreurs


def verifier_intuition(data, exos) -> list[str]:
    """`state/intuition.yaml` : `{matiere: [{id, raison}]}` (écrit par la session qui choisit les exercices d'intuition)."""
    if not data:
        return []
    if not isinstance(data, dict):
        return ["intuition.yaml : dictionnaire {matiere: [{id, raison}]} attendu"]
    erreurs, vus = [], set()
    for m, liste in data.items():
        if m not in E.MATIERES:
            erreurs.append(f"intuition.yaml : matière inconnue ({m})")
            continue
        if not isinstance(liste, list):
            erreurs.append(f"intuition.yaml : {m} : liste attendue")
            continue
        for x in liste:
            i = x.get("id") if isinstance(x, dict) else None
            if not i:
                erreurs.append(f"intuition.yaml : {m} : entrée sans id ({x})")
                continue
            if i not in exos:
                erreurs.append(f"intuition.yaml : exercice inconnu ({i})")
            elif exos[i].get("matiere") != m:
                erreurs.append(f"intuition.yaml : {i} est un exercice de {exos[i].get('matiere')}, pas de {m}")
            elif not E.planifiable(exos[i]):
                erreurs.append(f"intuition.yaml : {i} n'est pas planifiable (doublon ou indisponible)")
            if i in vus:
                erreurs.append(f"intuition.yaml : {i} en double")
            vus.add(i)
            if not str(x.get("raison") or "").strip():
                erreurs.append(f"intuition.yaml : {i} sans raison")
    return erreurs


def verifier(racine=E.RACINE) -> list[str]:
    erreurs = []
    # 1. chargement de tous les YAML
    charges = {}
    for f in sorted(list((racine / "state").glob("*.yaml")) + list((racine / "matieres").rglob("*.yaml"))):
        try:
            charges[f] = E.charger_yaml(f)
        except yaml.YAMLError as ex:
            erreurs.append(f"{f.relative_to(racine)} : YAML invalide ({str(ex).splitlines()[0]})")
    nom = lambda f: str(f.relative_to(racine))  # noqa: E731

    # 2. exercices : champs, ids uniques, doublon_de existant
    exos = {}
    for f, data in charges.items():
        if f.name.startswith("exercices") and f.parent.parent.name == "matieres":
            for e in data or []:
                if e.get("id") in exos:
                    erreurs.append(f"{nom(f)} : id en double {e['id']}")
                e.setdefault("matiere", f.parent.name)
                exos[e.get("id")] = e
                for c in CHAMPS_EXERCICE:
                    if c not in e:
                        erreurs.append(f"{nom(f)} : {e.get('id')} sans champ {c}")
                if e.get("importance") not in E.CATEGORIES:
                    erreurs.append(f"{nom(f)} : {e.get('id')} importance invalide ({e.get('importance')})")
    for e in exos.values():
        if e.get("doublon_de") and e["doublon_de"] not in exos:
            erreurs.append(f"{e['id']} : doublon_de inconnu ({e['doublon_de']})")

    # 3. dispo
    dispo = charges.get(racine / "state" / "dispo.yaml")
    if dispo is None:
        erreurs.append("state/dispo.yaml manquant ou vide")
    else:
        try:
            for c in ["debut", "examens", "minutes_exercices_jour", "minutes_cours_jour"]:
                assert c in dispo, f"champ {c} manquant"
            for c in ["debut", "fin", "examens", "annales_libres_des"]:
                if c in dispo:
                    E.en_date(dispo[c])
            for c in ["fin_par_matiere", "fin_cartes_par_matiere", "examens_par_matiere"]:   # 12/12/2026
                for m, v in (dispo.get(c) or {}).items():
                    assert m in E.MATIERES, f"{c} : matière inconnue ({m})"
                    E.en_date(v)
            for c in ["minutes_reprises_max", "cartes_par_jour", "minutes_jour_examen"]:
                assert c not in dispo or (isinstance(dispo[c], int) and dispo[c] >= 0), f"{c} : entier positif attendu"
            for x in dispo.get("exceptions", []):
                assert E.type_exception(x) in ("off", "quota", "veille"), f"type d'exception inconnu ({x['type']})"
                if E.type_exception(x) == "veille":        # 15/12/2026 : une date et des matières
                    E.en_date(x["date"])
                    inconnues = [m for m in x.get("matieres") or [] if m not in E.MATIERES]
                    assert not inconnues, f"veille du {x['date']} : matière inconnue ({', '.join(map(str, inconnues))})"
                    continue
                assert E.en_date(x["du"]) <= E.en_date(x["au"]), f"période inversée ({x['du']}..{x['au']})"
                assert isinstance(x.get("plafond", False), bool), "exception quota : plafond : booléen attendu"
            assert isinstance(dispo.get("examens_blancs_dates", False), bool), "examens_blancs_dates : booléen attendu"
            for m, j in (dispo.get("examen_blanc_des") or {}).items():       # 02/01/2027
                assert m in E.MATIERES, f"examen_blanc_des : matière inconnue ({m})"
                assert E.en_date(j) < E.examen_matiere(dispo, m), f"examen_blanc_des : {m} le {j}, pas avant son examen"
            for cle in ("limite_examen_blanc", "seulement_vitaux_des"):      # 16/12/2026
                for m in dispo.get(cle) or {}:
                    assert m in E.MATIERES, f"{cle} : matière inconnue ({m})"
            for k, ms in (dispo.get("matieres_du_jour") or {}).items():      # 17/12/2026
                E.en_date(k)
                assert ms and all(m in E.MATIERES for m in ms), f"matieres_du_jour {k} : matière inconnue ({ms})"
            for r in dispo.get("cartes_apres_fin") or []:
                assert r.get("matiere") in E.MATIERES, f"cartes_apres_fin : matière inconnue ({r.get('matiere')})"
                assert r.get("des"), f"cartes_apres_fin : `des` manquant ({r.get('matiere')})"
                assert E.en_date(r["debut"]) <= E.en_date(r["fin"]), f"cartes_apres_fin : période inversée ({r['debut']}..{r['fin']})"
                n = r.get("cartes_par_jour")               # 22/12/2026 : facultatif
                assert n is None or (type(n) is int and n > 0), f"cartes_apres_fin : cartes_par_jour invalide ({n})"
        except (AssertionError, KeyError, ValueError, TypeError) as ex:
            erreurs.append(f"state/dispo.yaml : {ex}")

    # 4. résultats
    res = charges.get(racine / "state" / "resultats.yaml")
    if not isinstance(res, list):
        erreurs.append("state/resultats.yaml : liste attendue")
    else:
        vus = set()
        for i, r in enumerate(res, 1):
            try:
                E.en_date(r["date"])
            except (KeyError, ValueError, TypeError):
                erreurs.append(f"resultats #{i} : date invalide")
            if r.get("exercice") not in exos:
                erreurs.append(f"resultats #{i} : exercice inconnu ({r.get('exercice')})")
            if r.get("resultat") not in E.RESULTATS:
                erreurs.append(f"resultats #{i} : résultat invalide ({r.get('resultat')})")
            if r.get("palier_aide") not in range(5):
                erreurs.append(f"resultats #{i} : palier_aide hors 0..4 ({r.get('palier_aide')})")
            if not r.get("questions") and ((r.get("resultat") == "reussi" and r.get("palier_aide") != 0)
                                           or (r.get("resultat") == "aide" and r.get("palier_aide") == 0)):
                erreurs.append(f"resultats #{i} : {r.get('resultat')} avec palier_aide {r.get('palier_aide')} "
                               "(`reussi` = palier 0, `aide` = palier 1 à 4)")
            cle = (r.get("exercice"), str(r.get("date")))
            if cle in vus:
                erreurs.append(f"resultats #{i} : deuxième résultat de {cle[0]} le {cle[1]}")
            vus.add(cle)
            if r.get("complet") and not r.get("questions"):
                erreurs.append(f"resultats #{i} : `complet` sans `questions`")
            qs = r.get("questions")
            if qs is not None:
                if not isinstance(qs, dict) or not qs or any(v not in E.RESULTATS for v in qs.values()):
                    erreurs.append(f"resultats #{i} : questions invalides ({qs})")
                elif (r.get("resultat") == "reussi") != all(v == "reussi" for v in qs.values()):
                    erreurs.append(f"resultats #{i} : résultat {r.get('resultat')} contraire aux questions "
                                   "(`reussi` si et seulement si toutes le sont)")
            pts = r.get("points")
            if pts is not None and (not isinstance(pts, dict) or not isinstance(qs, dict)
                                    or any(q not in qs or qs[q] == "reussi" or not t for q, t in pts.items())):
                erreurs.append(f"resultats #{i} : points invalides (une question non réussie de `questions` -> texte)")

    # 5. anki_plan et seance : simples journaux de ce qui a été proposé. Une carte proposée mais pas apprise
    # est proposée de nouveau (lecture d'Anki) : plus de contrôle de doublon, seulement des ids connus.
    cartes = {c["id"] for f, d in charges.items() if f.name == "cartes.yaml" for c in d or []}
    ap = charges.get(racine / "state" / "anki_plan.yaml")
    for jour, ids in (ap or {}).items():
        for i in ids:
            if i not in cartes:
                erreurs.append(f"anki_plan {jour} : carte inconnue {i}")
    seances = charges.get(racine / "state" / "seance.yaml")
    for jour, e in (seances or {}).items():
        try:
            E.en_date(jour)
        except (ValueError, TypeError):
            erreurs.append(f"seance {jour} : date invalide")
        for i in (e or {}).get("exercices") or []:
            if i not in exos:
                erreurs.append(f"seance {jour} : exercice inconnu {i}")
        for i in (e or {}).get("cartes") or []:
            if i not in cartes:
                erreurs.append(f"seance {jour} : carte inconnue {i}")

    # 5 bis. cartes d'exercices : tag `exercice` <=> champ `exercice` ; exercice connu, de la même matière,
    # une seule carte par exercice, notion renseignée (lue par plan.py)
    matiere_exo, sans_corrige = {}, set()
    for f, data in charges.items():
        if f.name.startswith("exercices") and f.parent.parent.name == "matieres":
            matiere_exo.update({e.get("id"): f.parent.name for e in data or []})
            sans_corrige |= {e.get("id") for e in data or [] if (e.get("corrige") or {}).get("statut") in ("absent", "verifie")}
    cartes_exo = {}
    for f, data in charges.items():
        if f.name != "cartes.yaml":
            continue
        for c in data or []:
            # 09/12/2026 : Anki n'affiche pas les formules entre $ ou $$ ; seulement \( \) et \[ \]
            if any("$" in str(c.get(k) or "") for k in ("recto", "verso")):
                erreurs.append(f"{nom(f)} : carte {c.get('id')} : formule entre $ (Anki ne l'affiche pas), "
                               "écrire \\( \\) en ligne et \\[ \\] en bloc")
            marque = "exercice" in (c.get("tags") or [])
            if marque != bool(c.get("exercice")):
                erreurs.append(f"{nom(f)} : carte {c.get('id')} : tag `exercice` et champ `exercice` vont ensemble")
            if not c.get("exercice"):
                continue
            x = c["exercice"]
            if x not in exos:
                erreurs.append(f"{nom(f)} : carte {c.get('id')} : exercice inconnu ({x})")
            elif matiere_exo.get(x) != f.parent.name:
                erreurs.append(f"{nom(f)} : carte {c.get('id')} : l'exercice {x} est en {matiere_exo.get(x)}")
            if x in cartes_exo:
                erreurs.append(f"{nom(f)} : deux cartes pour l'exercice {x} ({cartes_exo[x]}, {c.get('id')})")
            cartes_exo[x] = c.get("id")
            if "notion" not in c:
                erreurs.append(f"{nom(f)} : carte {c.get('id')} sans champ notion")
            if x in sans_corrige and "Pas de corrigé officiel" not in (c.get("source") or ""):
                erreurs.append(f"{nom(f)} : carte {c.get('id')} : exercice sans corrigé officiel, la source doit "
                               "dire « Pas de corrigé officiel : solution vérifiée par Claude, à confirmer »")

    # une carte d'exercice va dans le sous-paquet `Exercices` d'un chapitre où les cartes de cours existent déjà
    for f, data in charges.items():
        if f.name == "cartes.yaml":
            cours = {c.get("chapitre") for c in data or [] if "exercice" not in (c.get("tags") or [])}
            for c in data or []:
                if c.get("exercice") and c.get("chapitre") not in cours:
                    erreurs.append(f"{nom(f)} : carte {c.get('id')} : chapitre inconnu des cartes de cours ({c.get('chapitre')})")

    # 5 ter. notions : ids uniques ; une notion `type: prerequis` (L1-L2) porte un sous-chapitre existant du poly
    # (d'une notion du poly ou d'un exercice de la même matière) et `requis_par` (exercices ou notions qui l'utilisent) ;
    # toute carte (hors erreur) a une notion connue, et celle d'un prérequis est du même chapitre que la carte
    notions = {}
    for f, data in charges.items():
        if f.name == "notions.yaml" and f.parent.parent.name == "matieres":
            for n in data or []:
                if n.get("id") in notions:
                    erreurs.append(f"{nom(f)} : id de notion en double {n['id']}")
                notions[n.get("id")] = {**n, "matiere": f.parent.name}
    sc_poly = {}
    for e in exos.values():
        sc_poly.setdefault(matiere_exo.get(e.get("id")), set()).add(e.get("sous_chapitre"))
    for n in notions.values():
        if n.get("type") != "prerequis":
            sc_poly.setdefault(n["matiere"], set()).add(f"{n.get('chapitre')} > {n.get('sous_chapitre')}")
    for i, n in notions.items():                 # notions jumelles : ids connus, lien dans les deux sens
        mq = n.get("meme_que")
        if mq is None:
            continue
        if not isinstance(mq, list) or i in mq:
            erreurs.append(f"notion {i} : `meme_que` doit être une liste d'autres notions")
            continue
        for j in mq:
            if j not in notions:
                erreurs.append(f"notion {i} : meme_que inconnu ({j})")
            elif i not in (notions[j].get("meme_que") or []):
                erreurs.append(f"notion {i} : meme_que {j} sans le lien inverse")
    for i, n in notions.items():                 # `avec` : posée avec sa notion, un seul étage, même matière
        a = n.get("avec")
        if a is not None and (a not in notions or a == i or notions[a].get("avec") or notions[a]["matiere"] != n["matiere"]):
            erreurs.append(f"notion {i} : avec invalide ({a})")
    for n in notions.values():
        if n.get("type") != "prerequis":
            continue
        i = n.get("id")
        if not re.fullmatch(r"[a-z]+-p-\d{4}", str(i)):
            erreurs.append(f"notion prérequis {i} : id attendu `<préfixe>-p-NNNN`")
        for c in ("titre", "chapitre", "sous_chapitre", "enonce"):
            if not n.get(c):
                erreurs.append(f"notion prérequis {i} : champ {c} manquant")
        if f"{n.get('chapitre')} > {n.get('sous_chapitre')}" not in sc_poly.get(n["matiere"], set()):
            erreurs.append(f"notion prérequis {i} : sous-chapitre inconnu du poly ({n.get('chapitre')} > {n.get('sous_chapitre')})")
        if not n.get("requis_par"):
            erreurs.append(f"notion prérequis {i} : `requis_par` vide (exercices ou notions qui l'utilisent)")
        for x in n.get("requis_par") or []:
            if x not in exos and x not in notions:
                erreurs.append(f"notion prérequis {i} : requis_par inconnu ({x})")
    # 5 quater (règle du 25/11/2026) : toute notion du poly de Paris Cité (hors prérequis, hors notion tirée d'un
    # cours UVSQ en attendant le poly) a au moins une carte de cours du système, même si une ancienne carte (ECG ou
    # autre) la couvre ; `couverte_par: <notion>` quand une carte d'une notion voisine dit déjà exactement la même chose.
    avec_carte = {c.get("notion") for f, data in charges.items() if f.name == "cartes.yaml"
                  for c in data or [] if not c.get("exercice") and "exercice" not in (c.get("tags") or [])}
    for i, n in notions.items():
        fichier = str((n.get("source") or {}).get("fichier") or "")
        if n.get("type") == "prerequis" or "uvsq" in fichier.lower() or i in avec_carte:
            continue
        cp = n.get("couverte_par")
        if cp and cp in avec_carte:
            continue
        erreurs.append(f"notion {i} : aucune carte du poly (règle du 25/11/2026 : une ancienne carte ne suffit pas)"
                       + (f" ; couverte_par {cp} sans carte" if cp else ""))
    for f, data in charges.items():
        if f.name != "cartes.yaml":
            continue
        for c in data or []:
            k = c.get("notion")
            if not k and "erreur" not in (c.get("tags") or []) and not c.get("exercice"):
                erreurs.append(f"{nom(f)} : carte {c.get('id')} sans notion (un prérequis L1-L2 est une notion `type: prerequis`)")
            elif k and k not in notions:
                erreurs.append(f"{nom(f)} : carte {c.get('id')} : notion inconnue ({k})")
            elif k and notions[k].get("type") == "prerequis":
                neutre = lambda t: re.sub(r"[\$\^{}]", "", str(t))  # noqa: E731
                if neutre(notions[k].get("chapitre")) != neutre(c.get("chapitre")):
                    erreurs.append(f"{nom(f)} : carte {c.get('id')} : chapitre {c.get('chapitre')!r} différent de celui de la notion {k}")

    # 5 quater. modèle de compréhension (le fichier absent ou `notions: {}` est valide)
    erreurs += verifier_comprehension(charges.get(racine / "state" / "comprehension.yaml"), notions, exos)

    # 5 quinquies. exercices d'intuition (15/12/2026) : le fichier absent ou vide est valide
    erreurs += verifier_points(charges.get(racine / "state" / "points.yaml"), exos)
    erreurs += verifier_intuition(charges.get(racine / "state" / "intuition.yaml"), exos)

    # 5 sexies. 16/12/2026 : les sous-chapitres de départ de dispo.yaml existent (faute de frappe = règle sans effet)
    connus = {(e.get("matiere"), e.get("sous_chapitre")) for e in exos.values()} | {
        (n.get("matiere"), f"{n.get('chapitre')} > {n.get('sous_chapitre')}") for n in notions.values()}
    if isinstance(dispo, dict):
        departs = [("seulement_vitaux_des", m, sc) for m, sc in (dispo.get("seulement_vitaux_des") or {}).items()]
        departs += [("cartes_apres_fin", r.get("matiere"), r.get("des")) for r in dispo.get("cartes_apres_fin") or []
                    if isinstance(r, dict)]
        for cle, m, sc in departs:
            if m in E.MATIERES and sc and (m, sc) not in connus:
                erreurs.append(f"state/dispo.yaml : {cle} : sous-chapitre inconnu pour {m} ({sc})")
        for i in dispo.get("en_dernier") or []:                       # 01/01/2027
            if i not in exos or exos[i].get("annale_prioritaire"):
                erreurs.append(f"state/dispo.yaml : en_dernier : exercice inconnu ou annale ({i})")
        for n, i in (E.charger_yaml(racine / "state" / "anciens_exercices.yaml", {}) or {}).items():      # 01/01/2027
            if not isinstance(n, int) or i not in exos:
                erreurs.append(f"state/anciens_exercices.yaml : note {n} : exercice inconnu ({i})")
        for cle in ("tous_les_td", "bonus_vitaux"):                    # 23/12/2026
            if not isinstance(dispo.get(cle, False), bool):
                erreurs.append(f"state/dispo.yaml : {cle} : true ou false attendu")
        try:
            dates = [E.en_date(x) for x in dispo.get("fin_programme") or []]
            if dates != sorted(set(dates)):
                erreurs.append("state/dispo.yaml : fin_programme : dates croissantes attendues")
            if j := dispo.get("journee"):
                E.en_date(j["des"])
                if not all(isinstance(j[k], int) and j[k] >= 0 for k in ("anki", "cours", "exercices", "reprises")):
                    erreurs.append("state/dispo.yaml : journee : minutes entières attendues")
            q = dispo.get("reprise_cours")
            if q is not None:
                E.en_date(q["debut"])
                if not isinstance(q["apres"], int) or q["apres"] < 1:
                    erreurs.append("state/dispo.yaml : reprise_cours : `apres` doit être un entier positif")
                if not isinstance(q.get("par_examen", False), bool):
                    erreurs.append("state/dispo.yaml : reprise_cours : `par_examen` : true ou false attendu")
        except (KeyError, TypeError, ValueError) as ex:
            erreurs.append(f"state/dispo.yaml : fin_programme, journee ou reprise_cours invalide ({ex})")
        for r in dispo.get("exercices_en_plus") or []:
            try:
                m, liste = r["matiere"], r["ids"]
                E.en_date(r["des"])
                for i in liste:
                    e = exos.get(i)
                    if not e or e.get("matiere") != m:
                        erreurs.append(f"state/dispo.yaml : exercices_en_plus : exercice inconnu pour {m} ({i})")
                    elif e.get("annale_prioritaire"):
                        erreurs.append(f"state/dispo.yaml : exercices_en_plus : annale interdite ({i})")
            except (KeyError, TypeError, ValueError) as ex:
                erreurs.append(f"state/dispo.yaml : exercices_en_plus : entrée invalide ({ex})")

    # 6. blocs.yaml et avancement_cours.yaml
    blocs = charges.get(racine / "state" / "blocs.yaml")
    if blocs:
        for jour, b in blocs.items():
            try:
                E.en_date(jour)
            except (ValueError, TypeError):
                erreurs.append(f"blocs {jour} : date invalide")
            if not isinstance(b, dict) or b.get("matiere") not in E.MATIERES:
                erreurs.append(f"blocs {jour} : matière inconnue ({b})")
    av = charges.get(racine / "state" / "avancement_cours.yaml")
    if av:
        for m, sc in av.items():
            if m not in E.MATIERES:
                erreurs.append(f"avancement_cours : matière inconnue ({m})")
            elif sc is not None and not any(e.get("sous_chapitre") == sc for e in exos.values()) and not any(
                    n.get("matiere") == m and f"{n.get('chapitre')} > {n.get('sous_chapitre')}" == sc
                    for n in notions.values()):     # 14/12/2026 : le sous-chapitre d'une notion vaut aussi
                erreurs.append(f"avancement_cours : sous-chapitre inconnu pour {m} ({sc})")
    return erreurs


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    erreurs = verifier()
    for e in erreurs:
        print("ERREUR", e)
    print(f"{len(erreurs)} erreur(s)." if erreurs else "OK : aucun problème.")
    sys.exit(1 if erreurs else 0)


if __name__ == "__main__":
    main()
