"""16/12/2026 : seuls les vitaux à partir d'un sous-chapitre (`seulement_vitaux_des`) et cours hors examen donné après
`fin_cartes` (`cartes_apres_fin`)."""
import datetime as dt
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import etat as E  # noqa: E402
import plan as P  # noqa: E402
import test_regles as T  # noqa: E402

D = dt.date
ex, annale, ctx, res, ids, carte = T.ex, T.annale, T.ctx, T.res, T.ids, T.carte

CH3, CH4, CH5 = "Chapitre 3 - L > 3.5.1 A", "Chapitre 4 - V > 4.1.1 B", "Chapitre 5 - C > 5.1.1 C"
VITAUX = {"seulement_vitaux_des": {"proba": CH4}}


# =================================================================== seuls les vitaux
def exos_vitaux():
    an_ch4 = dict(annale("a-imp", "2023-24", "proba"), sous_chapitre=CH4, importance="important")
    an_vit = dict(annale("a-vit", "2022-23", "proba"), sous_chapitre=CH5, importance="vital")
    return [ex("v3", "proba", sc=CH3), ex("i3", "proba", sc=CH3, imp="important"),
            ex("v4", "proba", sc=CH4), ex("i4", "proba", sc=CH4, imp="important"),
            ex("s4", "proba", sc=CH4, imp="secondaire"), ex("x5", "proba", sc=CH5, imp="exotique"),
            ex("t4", "topologie", sc=CH4, imp="important"), an_ch4, an_vit]


def test_seulement_les_vitaux_dans_la_charge_l_objectif_et_le_perimetre():
    exos = exos_vitaux()
    c = ctx(exos, [], dispo={**VITAUX, "annales_a_la_fin": True})
    d = D(2026, 12, 17)
    et = P._etats(exos, [], d)
    assert [e["id"] for e in c["exercices"] if not P.dans_perimetre(c, e)] == ["i4", "s4", "x5", "a-imp"]
    par = P.bilan(c, d, exos, et)["par"]
    assert par["proba"] == {"annales": 10, "vital": 20, "important": 10}     # a-vit ; v3, v4 ; i3
    assert par["topologie"]["important"] == 10                               # les autres matières ne changent pas
    assert P.rythme(c, d, exos, et)["objectif"] == 5                         # v3, i3, v4, a-vit, t4
    sans = ctx(exos, [], dispo={"annales_a_la_fin": True})
    assert all(P.dans_perimetre(sans, e) for e in sans["exercices"])


def test_seulement_les_vitaux_dans_le_planning_annales_et_secondaire_comprises():
    dispo = {**VITAUX, "annales_a_la_fin": True, "minutes_exercices_jour": 400}
    p = P.plan_jour(ctx(exos_vitaux(), [], dispo=dispo), D(2026, 12, 17))
    assert not {"i4", "s4", "x5", "a-imp"} & set(ids(p)) and {"v3", "i3", "v4"} <= set(ids(p))
    # vitaux et importants restants vus : les annales s'ouvrent (les importants du ch. 4 ne les bloquent pas)
    vus = [res("2026-12-16", i) for i in ("v3", "i3", "v4", "t4")]
    p = P.plan_jour(ctx(exos_vitaux(), vus, dispo=dispo), D(2026, 12, 17))
    assert p["phase_annales"] is True and ids(p) == ["a-vit"]
    # plus rien de principal : le secondaire et l'exotique du ch. 4-5 ne reviennent pas pour autant
    p = P.plan_jour(ctx(exos_vitaux(), vus + [res("2026-12-16", "a-vit")], dispo=dispo), D(2026, 12, 17))
    assert ids(p) == []


# =================================================================== cours en avance
def donnees(n4=6):
    notions = {"p-ch3": T.notion("p-ch3", "Chapitre 3 - L", "3.5.1 A", "proba"),
               "t-ch3": T.notion("t-ch3", "Chapitre 3 - Compact", "3.1 D", "topologie")}
    for k in range(n4):
        notions[f"p4-{k}"] = T.notion(f"p4-{k}", "Chapitre 4 - V", f"4.{k + 1} B", "proba")
    return notions, [carte(f"c-{n}", n) for n in notions]


def dispo_avance(**kw):
    return {"fin": "2027-01-03", "fin_cartes": "2026-12-24", "notions_par_jour": 1,
            "fin_par_matiere": {"topologie": "2027-01-06", "proba": "2027-01-10"},
            "cartes_apres_fin": [
                {"matiere": "proba", "des": "Chapitre 4 - V > 4.1 B", "debut": "2026-12-25", "fin": "2027-01-06"},
                {"matiere": "topologie", "des": "Chapitre 3 - Compact > 3.1 D", "debut": "2026-12-25",
                 "fin": "2027-01-10"}], **kw}


def cartes_du_jour(c, d):
    return P.anki(c, P.plan_jour(c, d))


def nouveaux(a):
    return set(a["nouvelles"]) | set(a["requises"])


def test_cours_en_avance_hors_du_quota_avant_fin_cartes():
    notions, cartes = donnees()
    c = ctx([], notions=notions, cartes=cartes, dispo=dispo_avance())
    for d in (D(2026, 12, 17), D(2026, 12, 24)):
        a = cartes_du_jour(c, d)
        assert nouveaux(a) == {"c-p-ch3"} and a["avance"] == [] and a["plafond"]["restantes"] == 1, d
    sans = ctx([], notions=notions, cartes=cartes, dispo=dispo_avance(cartes_apres_fin=[]))
    assert cartes_du_jour(sans, D(2026, 12, 24))["plafond"]["restantes"] == 8      # avant : toutes au quota


def test_cours_en_avance_reparti_sur_les_jours_de_travail_dans_l_ordre_du_poly():
    notions, cartes = donnees(n4=30)
    c = ctx([], notions=notions, cartes=cartes, dispo=dispo_avance())
    a = cartes_du_jour(c, D(2026, 12, 25))                       # 25/12 -> 06/01 : 13 jours, 30 notions : 3 par jour
    assert a["avance"][:3] == ["c-p4-0", "c-p4-1", "c-p4-2"]
    assert [(x["matiere"], x["notions"], x["restantes"]) for x in a["avance_infos"]] == [("proba", 3, 30),
                                                                                       ("topologie", 1, 1)]
    assert "c-t-ch3" in a["avance"]
    a = cartes_du_jour(c, D(2027, 1, 5))                          # 2 jours restants : la moitié
    assert a["avance_infos"][0]["notions"] == 15
    a = cartes_du_jour(c, D(2027, 1, 8))                          # après `fin` : jusqu'au dernier jour (10/01)
    assert a["avance_infos"][0]["notions"] == 10


def test_cours_en_avance_a_rythme_fixe():
    """22/12/2026 : `cartes_par_jour` : notions entières, total le plus proche, au moins une, rien après `fin`."""
    notions, cartes = donnees(n4=6)
    cartes += [carte(f"c-p4-0-{k}", "p4-0") for k in range(2)] + [carte(f"c-p4-3-{k}", "p4-3") for k in range(6)]
    regle = {"matiere": "proba", "des": "Chapitre 4 - V > 4.1 B", "debut": "2026-12-25", "fin": "2026-12-27", "cartes_par_jour": 5}
    c = ctx([], notions=notions, cartes=cartes, dispo=dispo_avance(cartes_apres_fin=[regle]))
    a = cartes_du_jour(c, D(2026, 12, 25))                       # 3 + 1 + 1 cartes ; la notion de 7 cartes attend
    assert {"-".join(i.split("-")[:3]) for i in a["avance"]} == \
        {"c-p4-0", "c-p4-1", "c-p4-2"} and len(a["avance"]) == 5
    assert cartes_du_jour(c, D(2026, 12, 27))["avance_infos"][0]["notions"] == 3      # dernier jour : pas de rattrapage
    assert cartes_du_jour(c, D(2026, 12, 28))["avance"] == []
    sept = ctx([], notions=notions, cartes=cartes, dispo=dispo_avance(cartes_apres_fin=[{**regle, "cartes_par_jour": 9}]))
    assert len(cartes_du_jour(sept, D(2026, 12, 25))["avance"]) == 12                 # 12 est plus près de 9 que 5
    petit = ctx([], notions=notions, cartes=cartes, dispo=dispo_avance(cartes_apres_fin=[{**regle, "cartes_par_jour": 1}]))
    assert len(cartes_du_jour(petit, D(2026, 12, 25))["avance"]) == 3                 # au moins une notion entière


def test_cours_en_avance_au_dela_de_la_limite_de_cours_et_rien_les_jours_off():
    notions, cartes = donnees()
    avancement = {"topologie": "Chapitre 2 - Complet > 2.5 Baire"}
    dispo = dispo_avance(exceptions=[{"type": "off", "du": "2026-12-25", "au": "2026-12-25"}])
    c = ctx([], notions=notions, cartes=cartes, dispo=dispo, avancement=avancement)
    assert cartes_du_jour(c, D(2026, 12, 25))["avance"] == []
    assert "c-t-ch3" in cartes_du_jour(c, D(2026, 12, 26))["avance"]


def test_cours_en_avance_requis_seulement_si_un_exercice_du_jour_le_cite():
    notions, cartes = donnees()
    exos = [ex("v4", "proba", sc="Chapitre 4 - V > 4.3 B", notions=["p4-2"])]
    c = ctx(exos, notions=notions, cartes=cartes, dispo=dispo_avance(), blocs={})
    p = P.plan_jour(c, D(2026, 12, 17))
    a = P.anki(c, p)
    assert "v4" in ids(p)
    assert "c-p4-2" in a["requises"] + a["nouvelles"] and "c-p4-2" in a["d_abord"]     # citée : comme aujourd'hui
    assert not {"c-p4-0", "c-p4-1"} & nouveaux(a)        # seulement avant le bloc, non citées : elles attendent le 25/12
    assert "c-p-ch3" in nouveaux(a)                       # le quota normal n'est pas amputé par la carte en avance


def test_cours_en_avance_fini_avant_la_veille_et_rien_le_jour_de_l_examen():
    notions, cartes = donnees(n4=30)
    veilles = [{"type": "veille", "date": "2027-01-06", "matieres": ["topologie"]},
               {"type": "veille", "date": "2027-01-10", "matieres": ["proba"]}]
    regles = [{"matiere": "proba", "des": "Chapitre 4 - V > 4.1 B", "debut": "2026-12-25", "fin": "2027-01-10"},
              {"matiere": "topologie", "des": "Chapitre 3 - Compact > 3.1 D", "debut": "2026-12-25", "fin": "2027-01-06"}]
    c = ctx([], notions=notions, cartes=cartes, dispo=dispo_avance(
        cartes_apres_fin=regles, exceptions=veilles, examens_par_matiere={"topologie": "2027-01-07"}))
    matieres = lambda d: [x["matiere"] for x in cartes_du_jour(c, d)["avance_infos"]]  # noqa: E731
    assert matieres(D(2027, 1, 5)) == ["proba", "topologie"]       # dernier jour de la topologie : tout ce qui reste
    assert cartes_du_jour(c, D(2027, 1, 5))["avance_infos"][1]["notions"] == 1
    assert matieres(D(2027, 1, 6)) == ["proba"] and matieres(D(2027, 1, 7)) == []    # veille, puis jour d'examen
    assert cartes_du_jour(c, D(2027, 1, 9))["avance_infos"][0]["notions"] == 30    # la veille du 10/01 ne compte pas
    assert P.jour_avant_examen(c["dispo"], D(2027, 1, 9), "proba") and not P.jour_avant_examen(c["dispo"], D(2027, 1, 10), "proba")


# =================================================================== exercices au-delà de la limite de cours
CH2 = "Chapitre 2 - Complet > 2.5 Baire"


def topo_en_plus(vus=()):
    exos = [ex("base", "topologie", sc=CH2), ex("hors", "topologie", sc=CH3),
            dict(annale("an", "2023-24"), sous_chapitre=CH2),
            *[ex(f"app{k}", "topologie", sc=CH3 if k < 3 else CH5, t=20) for k in range(6)]]
    dispo = {"annales_a_la_fin": True, "fin_par_matiere": {"topologie": "2027-01-06"},
             "examens_par_matiere": {"topologie": "2027-01-07"},
             "exceptions": [{"type": "veille", "date": "2027-01-06", "matieres": ["topologie"]}],
             "exercices_en_plus": [{"matiere": "topologie", "des": "2026-12-25", "ids": [f"app{k}" for k in range(6)]}]}
    return ctx(exos, [res("2026-12-16", i) for i in vus], dispo=dispo, avancement={"topologie": CH2})


def test_exercices_en_plus_dans_la_charge_mais_pas_avant_leur_date():
    c, d = topo_en_plus(), D(2026, 12, 17)
    et = P._etats(c["exercices"], [], d)
    assert [e["id"] for e in c["exercices"] if not P.dans_perimetre(c, e)] == ["hors"]
    assert P.bilan(c, d, c["exercices"], et)["par"]["topologie"]["vital"] == 130       # base + 6 x 20
    assert P.rythme(c, d, c["exercices"], et)["objectif"] == 8
    for d in (D(2026, 12, 17), D(2026, 12, 24)):
        assert ids(P.plan_jour(topo_en_plus(), d)) == ["base"], d
    # ils ne retardent pas les annales : la base vue, l'annale s'ouvre
    p = P.plan_jour(topo_en_plus(["base"]), D(2026, 12, 17))
    assert p["phase_annales"] is True and ids(p) == ["an"]


def test_exercices_en_plus_repartis_et_finis_avant_la_veille():
    c, faits = topo_en_plus(["base", "an"]), []
    for d in E.jours(D(2026, 12, 25), D(2027, 1, 7)):
        p = P.plan_jour(c, d)
        du_jour = [e["id"] for e, g in p["items"] if g == "application"]
        assert len(du_jour) <= 1 or d == D(2027, 1, 5), d               # 120 min sur 12 jours : un par jour
        if d >= D(2027, 1, 6):
            assert du_jour == [], d
        faits += du_jour
        c["resultats"] += [res(str(d), i) for i in du_jour]
    assert faits == [f"app{k}" for k in range(6)]
    # pris en retard : tout ce qui reste passe le 05/01, quitte à allonger le budget
    c = topo_en_plus(["base", "an"])
    c["dispo"]["minutes_exercices_jour"] = 30
    c["dispo"]["exceptions"] = c["dispo"]["exceptions"][:1]
    p = P.plan_jour(c, D(2027, 1, 5))
    assert ids(p) == [f"app{k}" for k in range(6)] and p["info"]["minutes_exercices"] >= 120
    lignes = P.rediger(c, p, P.anki(c, p))
    assert any(l.startswith("### Application hors limite de cours") for l in lignes)


def test_cours_en_avance_dans_now_et_dans_le_journal():
    notions, cartes = donnees()
    c = ctx([], notions=notions, cartes=cartes, dispo=dispo_avance())
    p = P.plan_jour(c, D(2026, 12, 26))
    a = P.anki(c, p)
    lignes = P.rediger(c, p, a)
    i = next(k for k, x in enumerate(lignes) if x.startswith("## Cours en avance (hors examen)"))
    assert lignes[i].endswith("2 notions")
    assert "Probabilités dès le chapitre 4 : 1 notions sur 6 restantes, jusqu'au 2027-01-06" in lignes[i + 1]
    assert lignes[i + 2] == "```" and '"Id:c-p4-0"' in lignes[i + 3] and '"Id:c-t-ch3"' in lignes[i + 3]
    assert {"c-p4-0", "c-t-ch3"} <= set(P.cartes_proposees(a))
    # rien avant le 25/12 : pas de section
    p = P.plan_jour(c, D(2026, 12, 24))
    assert not any("Cours en avance" in x for x in P.rediger(c, p, P.anki(c, p)))


def test_check_dispo_vitaux_et_cartes_apres_fin(tmp_path):
    import check as C
    (tmp_path / "state").mkdir()
    for m in E.MATIERES:
        (tmp_path / "matieres" / m).mkdir(parents=True)
    ecrire = lambda chemin, d: (tmp_path / chemin).write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")  # noqa: E731
    ecrire("state/resultats.yaml", [])
    ecrire("matieres/proba/notions.yaml", [{"id": "n", "type": "definition", "chapitre": "Chapitre 4 - V",
                                            "sous_chapitre": "4.1 B"}])
    bon = {"matiere": "proba", "des": "Chapitre 4 - V > 4.1 B", "debut": "2026-12-25", "fin": "2027-01-06"}

    def erreurs(**kw):
        ecrire("state/dispo.yaml", ctx([], dispo=kw)["dispo"])
        return [x for x in C.verifier(tmp_path) if "dispo.yaml" in x]
    assert erreurs(cartes_apres_fin=[bon], seulement_vitaux_des={"proba": "Chapitre 4 - V > 4.1 B"}) == []
    assert any("sous-chapitre inconnu" in x for x in erreurs(seulement_vitaux_des={"proba": "Chapitre 9 - Z > 9.1"}))
    assert any("sous-chapitre inconnu" in x for x in erreurs(cartes_apres_fin=[{**bon, "des": "Chapitre 4 - V"}]))
    assert any("matière inconnue" in x for x in erreurs(seulement_vitaux_des={"algebre": "x"}))
    assert any("période inversée" in x for x in erreurs(cartes_apres_fin=[{**bon, "fin": "2026-12-01"}]))
    assert erreurs(cartes_apres_fin=[{**bon, "cartes_par_jour": 10}]) == []
    assert any("cartes_par_jour invalide" in x for x in erreurs(cartes_apres_fin=[{**bon, "cartes_par_jour": 0}]))
