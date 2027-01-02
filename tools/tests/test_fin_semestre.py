"""Règles de fin de semestre (15/12/2026) : exercices d'intuition, examens blancs datés, veille d'examen."""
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
ex, annale, ctx, res, ids = T.ex, T.annale, T.ctx, T.res, T.ids


def an(id, annee, nature, matiere="proba", t=20):
    return dict(annale(id, annee, matiere, t), annale={"nature": nature, "annee": annee})


def genres(p, g):
    return [e["id"] for e, x in p["items"] if x.split(" ")[0] == g]


def texte(c, p):
    return "\n".join(P.rediger(c, p, P.anki(c, p)))


# =================================================================== 1. exercices d'intuition
def donnees_intuition():
    exos = [ex("v1", "proba", t=20), dict(ex("i1", "proba", imp="important", t=20)),
            dict(ex("s1", "proba", imp="secondaire", t=30), titre="intuition secondaire"),
            an("a-vieille", "2023-24", "exam"), an("a-blanc", "2025-26", "exam")]
    return exos, {"proba": [{"id": "s1", "raison": "pourquoi l'indépendance deux à deux ne suffit pas"}]}


def plan_intu(resultats, intuition, d=D(2026, 12, 10)):
    exos, _ = donnees_intuition()
    c = ctx(exos, resultats, dispo={"annales_a_la_fin": True, "minutes_exercices_jour": 400}, intuition=intuition)
    return c, P.plan_jour(c, d)


def test_intuition_absente_ou_vide_ne_change_rien():
    _, intu = donnees_intuition()
    tout = [res("2026-12-01", i) for i in ("v1", "i1", "a-vieille")]
    ref = P.plan_jour(ctx(donnees_intuition()[0], tout, dispo={"annales_a_la_fin": True}), D(2026, 12, 10))
    for vide in (None, {}, {"proba": []}, {"proba": None}):
        c = ctx(donnees_intuition()[0], tout, dispo={"annales_a_la_fin": True}, intuition=vide)
        p = P.plan_jour(c, D(2026, 12, 10))
        assert [(e["id"], g) for e, g in p["items"]] == [(e["id"], g) for e, g in ref["items"]]
        assert "intuition" not in p["bilan"]["par"]["proba"]
    assert P.intuition_ids({"intuition": vide}) == {}
    assert intu                       # le jeu de données sert bien d'exemple non vide


def test_intuition_lue_depuis_state_et_fichier_absent(tmp_path):
    (tmp_path / "state").mkdir()
    assert P.contexte(tmp_path)["intuition"] == {}                         # fichier absent : rien
    (tmp_path / "state" / "intuition.yaml").write_text("", encoding="utf-8")
    assert not P.intuition_ids(P.contexte(tmp_path))                       # fichier vide : rien
    (tmp_path / "state" / "intuition.yaml").write_text(
        yaml.safe_dump({"mesure": [{"id": "m1", "raison": "r"}], "proba": [{"id": "p1", "raison": "q"}]}), encoding="utf-8")
    assert P.intuition_ids(P.contexte(tmp_path)) == {"m1": {"matiere": "mesure", "raison": "r"},
                                                     "p1": {"matiere": "proba", "raison": "q"}}


def test_intuition_dans_la_charge_et_l_objectif_quelle_que_soit_l_importance():
    exos, intu = donnees_intuition()
    c = ctx(exos, [], dispo={"annales_a_la_fin": True}, intuition=intu)
    d = D(2026, 12, 10)
    et = P._etats(exos, [], d)
    par = P.bilan(c, d, exos, et)["par"]["proba"]
    assert par["intuition"] == 30 and par["vital"] == 20 and par["important"] == 20   # s1 est secondaire
    sans = ctx(exos, [], dispo={"annales_a_la_fin": True})
    assert P.bilan(sans, d, exos, et)["total"] + 30 == P.bilan(c, d, exos, et)["total"]
    r, r0 = P.rythme(c, d, exos, et), P.rythme(sans, d, exos, et)
    assert r["objectif"] == r0["objectif"] + 1 and r["charge"] == r0["charge"] + 30
    # calibrage : plus de charge, donc au moins autant de minutes par jour
    c.update(dispo={**c["dispo"], "calibrer_exercices": True})
    sans["dispo"]["calibrer_exercices"] = True
    assert P.bilan(c, d, exos, et)["besoin_jour"] >= P.bilan(sans, d, exos, et)["besoin_jour"]


def test_intuition_seulement_apres_la_base_de_la_matiere():
    _, intu = donnees_intuition()
    # rien vu : pas d'intuition ; vital et important vus mais pas l'annale : toujours pas
    assert genres(plan_intu([], intu)[1], "intuition") == []
    base = [res("2026-12-01", "v1"), res("2026-12-01", "i1")]
    assert genres(plan_intu(base, intu)[1], "intuition") == []
    # + l'annale hors examen blanc : l'intuition passe, avant l'examen blanc (dernière année d'annale)
    p = plan_intu(base + [res("2026-12-02", "a-vieille")], intu)[1]
    assert genres(p, "intuition") == ["s1"]
    ordre = ids(p)
    assert ordre.index("s1") < ordre.index("a-blanc")
    # déjà vu : plus rien
    p = plan_intu(base + [res("2026-12-02", "a-vieille"), res("2026-12-03", "s1")], intu)[1]
    assert genres(p, "intuition") == []


def test_intuition_vitale_ne_bloque_ni_les_annales_ni_elle_meme():
    # une intuition de catégorie vital fait partie de la base… mais passe par la voie intuition (pas de blocage circulaire)
    exos = [ex("v1", "proba"), ex("v2", "proba"), an("a1", "2023-24", "exam"), an("a2", "2025-26", "exam")]
    c = ctx(exos, [res("2026-12-01", "v1")], dispo={"annales_a_la_fin": True},
            intuition={"proba": [{"id": "v2", "raison": "r"}]})
    p = P.plan_jour(c, D(2026, 12, 10))
    assert p["phase_annales"] is True and "a1" in ids(p)                     # v2 (intuition) ne bloque pas les annales
    assert genres(p, "intuition") == []                                       # a1 pas encore vue : intuition après
    c = ctx(exos, [res("2026-12-01", "v1"), res("2026-12-02", "a1")], dispo={"annales_a_la_fin": True},
            intuition={"proba": [{"id": "v2", "raison": "r"}]})
    assert genres(P.plan_jour(c, D(2026, 12, 10)), "intuition") == ["v2"]


def test_intuition_marquee_dans_now_avec_sa_raison():
    exos, intu = donnees_intuition()
    c = ctx(exos, [res("2026-12-01", i) for i in ("v1", "i1", "a-vieille")], dispo={"annales_a_la_fin": True},
            intuition=intu)
    p = P.plan_jour(c, D(2026, 12, 10))
    t = texte(c, p)
    ligne = next(x for x in t.splitlines() if "`s1`" in x)
    assert "intuition : pourquoi l'indépendance" in ligne
    assert "### Intuition" in t and t.index("### Intuition") < t.index("`s1`")


def test_intuition_hors_perimetre_ou_matiere_en_veille_pas_planifiee():
    exos, intu = donnees_intuition()
    tout = [res("2026-12-01", i) for i in ("v1", "i1", "a-vieille")]
    c = ctx(exos, tout, dispo={"annales_a_la_fin": True}, intuition=intu, avancement={"proba": "Chapitre 0 - X > 0.1"})
    assert genres(P.plan_jour(c, D(2026, 12, 10)), "intuition") == []         # s1 (sous-chapitre S1) au-delà de la limite


# =================================================================== 2. examens blancs datés
def dispo_blanc(**kw):
    return {"annales_a_la_fin": True, "examens_blancs_dates": True, "fin": "2027-01-10", "examens": "2027-01-04",
            "examens_par_matiere": {"topologie": "2027-01-07", "proba": "2027-01-11", "mesure": "2027-01-11"},
            "minutes_exercices_jour": 300, **kw}


def exos_blancs():
    return [an("t-par", "2023-24", "partiel", "topologie", 30), an("t-exam", "2023-24", "exam", "topologie", 75),
            an("t-vieux", "2021-22", "exam", "topologie", 30),
            an("m-exam", "2025-26", "exam", "modelisation", 45), an("m-par", "2025-26", "partiel", "modelisation", 45),
            an("p-exam", "2025-26", "exam", "proba", 20), an("p-par1", "2025-26", "partiel", "proba", 40),
            an("p-par2", "2025-26", "partiel", "proba", 35)]


def test_examen_blanc_pas_avant_j_moins_4_puis_en_tete_jusqu_a_ce_qu_il_soit_fait():
    exos = exos_blancs()
    c = ctx(exos, [], dispo=dispo_blanc())
    for j, attendu in ((2, False), (3, True), (4, True), (5, True), (6, True)):      # examen de topologie le 07/01
        p = P.plan_jour(c, D(2027, 1, j))
        assert (p.get("blanc") or {}).get("matiere") == ("topologie" if attendu else None) or (
            j == 2 and p["blanc"]["matiere"] == "modelisation"), j      # le 02/01, seul celui de modélisation (J-2) est ouvert
    p = P.plan_jour(c, D(2027, 1, 3))
    assert genres(p, "blanc") == ["t-exam"] and p["blanc"]["matiere"] == "topologie" and p["blanc"]["duree"] == 120
    assert "t-exam" not in genres(p, "annale") and "t-exam" not in [e for e in genres(p, "annale")]
    # fait : il ne revient plus
    c = ctx(exos, [res("2027-01-03", "t-exam")], dispo=dispo_blanc())
    assert genres(P.plan_jour(c, D(2027, 1, 4)), "blanc") == []
    # le jour de l'examen : plus de blanc
    assert "t-exam" not in genres(P.plan_jour(ctx(exos, [], dispo=dispo_blanc()), D(2027, 1, 7)), "blanc")


def test_examen_blanc_pas_avant_la_date_choisie():
    # 02/01/2027 : il veut le blanc de topologie le 05/01 (J-2), après avoir refait ses anciens exercices
    d = dispo_blanc(examen_blanc_des={"topologie": "2027-01-05"})
    c = ctx(exos_blancs(), [], dispo=d)
    for j in (3, 4):
        p = P.plan_jour(c, D(2027, 1, j))
        assert "t-exam" not in genres(p, "blanc") and "t-exam" not in genres(p, "annale"), j
    assert genres(P.plan_jour(c, D(2027, 1, 5)), "blanc") == ["t-exam"]
    # une date plus tôt que J-4 ne l'avance pas
    tot = dispo_blanc(examen_blanc_des={"topologie": "2026-12-01"})
    assert P.premier_jour_blanc(tot, "topologie") == D(2027, 1, 3)


def test_examen_blanc_hors_fenetre_ne_passe_jamais_par_les_annales_ordinaires():
    exos = exos_blancs()
    c = ctx(exos, [], dispo=dispo_blanc())
    p = P.plan_jour(c, D(2026, 12, 20))
    assert genres(p, "blanc") == [] and "t-exam" not in genres(p, "annale")
    assert {"t-par", "t-vieux"} & set(genres(p, "annale"))                   # le partiel de 2023-24 reste une annale ordinaire


def test_examen_blanc_dernier_examen_de_la_matiere_et_complete_par_le_partiel_si_trop_court():
    c = ctx(exos_blancs(), [], dispo=dispo_blanc())
    bl = P.examens_blancs(c, c["exercices"], True)
    assert [e["id"] for e in bl["topologie"]] == ["t-exam"]                    # 75 min >= la moitié de 2 h
    assert [e["id"] for e in bl["modelisation"]] == ["m-exam"]                 # 45 min >= la moitié de 1 h 30
    assert [e["id"] for e in bl["proba"]] == ["p-exam", "p-par1", "p-par2"]    # 20 min < 45 : complété par le partiel
    assert "mesure" not in bl
    p = P.plan_jour(c, D(2027, 1, 8))
    assert p["blanc"]["matiere"] == "proba" and p["blanc"]["complete"] and p["blanc"]["duree"] == 90
    # définition d'avant (sans `examens_blancs_dates`) : toute la dernière année
    anc = ctx(exos_blancs(), [], dispo={"annales_a_la_fin": True})
    assert [e["id"] for e in P.examens_blancs(anc, anc["exercices"], False)["topologie"]] == ["t-par", "t-exam"]


def test_examen_blanc_mesure_sans_annale_de_paris_cite_aucun():
    # mesure : seulement des annales UVSQ (non prioritaires), comme dans les données réelles
    exos = [dict(an("mes-1", "2025-26", "exam", "mesure"), annale_prioritaire=False)]
    c = ctx(exos, [], dispo=dispo_blanc())
    assert P._derniere_annee(exos) == {} and P.examens_blancs(c, exos, True) == {}
    assert genres(P.plan_jour(c, D(2027, 1, 8)), "blanc") == []


def test_examen_blanc_mesure_annale_de_paris_cite_seule_en_3_h():
    # 16/12/2026 : contrôle final de Paris Cité du 05/01/2026 (3 h, `annale.duree_min`) ; une annale UVSQ marquée
    # prioritaire de la même année (entraînement) reste une annale ordinaire, jamais dans le blanc.
    def pc(id, t):
        return dict(an(id, "2025-26", "exam", "mesure", t),
                    annale={"nature": "exam", "annee": "2025-26", "duree_min": 180})
    uvsq = dict(an("mes-uvsq", "2025-26", "exam", "mesure", 40),
                sources=[{"etab": "uvsq", "fichier": "uvsq/examen.pdf", "page": 1, "numero": "Ex 2"}])
    vieille = dict(an("mes-uvsq-vieux", "2024-25", "exam", "mesure", 30),
                   sources=[{"etab": "uvsq", "fichier": "uvsq/examen.pdf", "page": 1, "numero": "Ex 1"}])
    exos = [pc("mes-cours", 50), pc("mes-ex1", 40), pc("mes-ex2", 45), pc("mes-ex3", 45), uvsq, vieille]
    c = ctx(exos, [], dispo=dispo_blanc())
    assert P._derniere_annee(exos) == {"mesure": "2025-26"}
    bl = P.examens_blancs(c, c["exercices"], True)
    assert [e["id"] for e in bl["mesure"]] == ["mes-cours", "mes-ex1", "mes-ex2", "mes-ex3"]
    assert P.duree_blanc("mesure", bl["mesure"]) == 180
    p = P.plan_jour(c, D(2027, 1, 8))                       # examen de mesure le 11/01 ; J-4 = examen de topologie
    assert p["blanc"]["matiere"] == "mesure" and p["blanc"]["duree"] == 180
    assert genres(p, "blanc") == ["mes-cours", "mes-ex1", "mes-ex2", "mes-ex3"]
    assert "mes-uvsq" not in genres(p, "blanc")
    # avant J-4, les annales UVSQ prioritaires passent comme annales ordinaires, jamais le blanc
    p = P.plan_jour(c, D(2026, 12, 20))
    assert genres(p, "blanc") == [] and {"mes-uvsq", "mes-uvsq-vieux"} <= set(genres(p, "annale"))
    assert not {"mes-cours", "mes-ex1"} & set(genres(p, "annale"))


def test_examen_blanc_durees():
    assert [P.duree_blanc(m, []) for m in ("topologie", "modelisation", "proba", "mesure")] == [120, 90, 90, 180]
    es = [dict(an("x", "2025-26", "exam", "mesure"), annale={"nature": "exam", "annee": "2025-26", "duree_min": 150})]
    assert P.duree_blanc("mesure", es) == 150
    assert [P.heures(x) for x in (120, 90, 150, 45)] == ["2 h", "1 h 30", "2 h 30", "45 min"]


def test_examen_blanc_un_par_jour_le_plus_proche_d_abord_et_toujours_entier():
    exos = exos_blancs()
    d = dispo_blanc(examens_par_matiere={"topologie": "2027-01-07", "proba": "2027-01-07", "modelisation": "2027-01-20"})
    c = ctx(exos, [], dispo=d)
    p = P.plan_jour(c, D(2027, 1, 3))
    assert p["blanc"]["matiere"] == "topologie"                                # même examen : l'ordre des matières
    c = ctx(exos, [res("2027-01-03", "t-exam")], dispo=d)
    assert P.plan_jour(c, D(2027, 1, 4))["blanc"]["matiere"] == "proba"
    # le blanc dépasse le budget du jour : il est donné entier et le budget affiché suit
    petit = ctx(exos, [], dispo=dispo_blanc(minutes_exercices_jour=30))
    p = P.plan_jour(petit, D(2027, 1, 3))
    assert genres(p, "blanc") == ["t-exam"] and p["info"]["minutes_exercices"] >= 75


def test_jour_d_examen_rien_de_nouveau_quelle_que_soit_la_matiere():
    # 16/12/2026 : topologie le 07/01, J-4 des examens du 11/01 : le blanc attend le 08/01
    exos = [ex("t1", "topologie", sc="A"), ex("p1", "proba", sc="A"),
            an("mes-exam", "2025-26", "exam", "mesure", 180), an("p-exam", "2025-26", "exam", "proba", 90)]
    d = dispo_blanc(fin="2027-01-10")                      # topologie sans `fin_par_matiere` : encore active le 07/01
    c = ctx(exos, [], dispo=d)
    p = P.plan_jour(c, D(2027, 1, 7))
    # 17/12/2026 : ni la topologie qui passe, ni les autres matières, ni aucun blanc
    assert p["items"] == [] and not p.get("blanc") and p["info"]["minutes_exercices"] == 0
    assert p["info"]["examen_jour"] == ["topologie"] and not p["info"]["off"]
    a = P.anki(c, p)
    assert not (a["nouvelles"] + a["requises"] + a["avance"] + a["exercices"] + a["anciennes"])
    t = texte(c, p)
    assert "Jour d'examen : rien de nouveau." in t and "`is:due`" in t and "## Exercices" not in t
    # une séance lancée ce jour-là, même hors calendrier (11/01, après la dernière échéance), reste vide
    for j in (D(2027, 1, 7), D(2027, 1, 11)):
        assert P.plan_jour(c, j, seance=True)["items"] == [], j
    p = P.plan_jour(c, D(2027, 1, 8))
    assert p["blanc"]["matiere"] == "mesure"
    c2 = ctx(exos, [res("2027-01-08", "mes-exam")], dispo=d)
    assert P.plan_jour(c2, D(2027, 1, 9))["blanc"]["matiere"] == "proba"
    assert P.premier_jour_blanc(c["dispo"], "mesure") == D(2027, 1, 8)
    assert P.premier_jour_blanc(c["dispo"], "proba") == D(2027, 1, 8)
    assert P.premier_jour_blanc(c["dispo"], "topologie") == D(2027, 1, 3)
    assert "mesure dès le 2027-01-08" in texte(c, P.plan_jour(c, D(2027, 1, 8)))
    # la date supposée `examens` (04/01, modélisation) ne compte pas : seulement `examens_par_matiere`
    assert E.matieres_en_examen(c["dispo"], D(2027, 1, 4)) == set()
    assert E.matieres_en_examen(c["dispo"], D(2027, 1, 11)) == {"proba", "mesure"}


def test_jour_d_examen_trois_heures_de_travail():
    """22/12/2026 : `minutes_jour_examen`. Autres matières ce jour-là ; révision seule si un examen suit le lendemain."""
    d = dispo_blanc(fin="2027-01-12", minutes_jour_examen=180, minutes_cours_jour=30, calibrer_exercices=True,
                    examens_par_matiere={"topologie": "2027-01-07", "modelisation": "2027-01-11", "mesure": "2027-01-12",
                                         "proba": "2027-01-13"},
                    fin_par_matiere={"topologie": "2027-01-06", "modelisation": "2027-01-10", "mesure": "2027-01-11",
                                     "proba": "2027-01-12"},
                    exceptions=[{"type": "veille", "date": "2027-01-11", "matieres": ["mesure"]},
                                {"type": "veille", "date": "2027-01-12", "matieres": ["proba"]}])
    exos = [ex("t1", "topologie", sc="A"), an("m-exam", "2025-26", "exam", "modelisation", 90)] + \
        [ex(f"p{k}", "proba", sc="A", t=60) for k in range(40)]
    c = ctx(exos, [], dispo=d)
    p = P.plan_jour(c, D(2027, 1, 7))
    # 150 min d'exercices et 30 de cours, jamais relevés par le calibrage ; ni la matière qui passe, ni un blanc
    assert p["info"]["minutes_exercices"] == 150 and p["bilan"]["besoin_jour"] > 150
    assert p["items"] and {e["matiere"] for e, _ in p["items"]} == {"proba"} and not p.get("blanc")
    assert "jour d'examen" in texte(c, p).splitlines()[0]
    # le 11 : la mesure passe le lendemain, 3 h de révision, rien de nouveau (même pour la proba)
    p = P.plan_jour(c, D(2027, 1, 11))
    t = texte(c, p)
    assert p["items"] == [] and "3 h de révision" in t and "Veille d'examen : Mesure" in t and "Probabilités" not in t
    # le 13, dernier examen : rien
    assert P.plan_jour(c, D(2027, 1, 13))["items"] == [] and "révision" not in texte(c, P.plan_jour(c, D(2027, 1, 13)))


def test_rythme_requis_est_celui_de_l_echeance_la_plus_exigeante():
    """22/12/2026 : sans exercice sur 7 jours, la ligne « Rythme » annonçait la topologie seule comme un total."""
    exos = [ex(f"t{k}", "topologie", t=20) for k in range(4)] + [ex(f"p{k}", "proba", t=20) for k in range(30)]
    d = D(2026, 12, 10)
    c = ctx(exos, [], dispo={"premier_passage": True, "exceptions": [], "fin": "2026-12-23",
                             "fin_par_matiere": {"topologie": "2026-12-16", "proba": "2026-12-23"}})

    def r_de(c, jour=d):
        return P.rythme(c, jour, exos, P._etats(exos, c["resultats"], jour, True))
    r = r_de(c)
    # topologie : 4 en 7 jours ; tout : 34 en 14 jours, plus exigeant
    assert (r["requis"], r["requis_reste"], r["jours"], r["requis_fin"]) == (17, 34, 14, D(2026, 12, 23))
    t = "\n".join(P.lignes_rythme(r, 9999, True))
    assert "il faut 17 exercices" in t and "34 exercices, topologie, proba" in t and "pas fini le 2026-12-23**" in t
    # la première échéance l'emporte quand elle est la plus serrée, et la ligne nomme sa matière
    c2 = dict(c, dispo=dict(c["dispo"], fin_par_matiere={"topologie": "2026-12-10", "proba": "2026-12-23"}))
    r = r_de(c2)
    assert r["requis"] == 28 and r["requis_matieres"] == ["topologie"]
    # avec un rythme observé, la projection garde l'échéance la plus en retard
    c3 = dict(c, resultats=[res("2026-12-08", "t0"), res("2026-12-08", "t1")])
    r = r_de(c3)
    assert r["fin"] == D(2026, 12, 23) and r["fin_projetee"] > r["fin"] and r["requis_reste"] == 32
    # veille de la topologie : ses exercices restants sont signalés, pas comptés dans le requis
    c4 = dict(c2, dispo=dict(c2["dispo"], exceptions=[{"type": "veille", "date": "2026-12-10", "matieres": ["topologie"]}]))
    r = r_de(c4)
    assert len(r["perdus"]) == 4 and (r["requis_reste"], r["requis_matieres"]) == (30, ["proba"])
    assert "plus aucun jour de travail pour 4 exercices (topologie)" in "\n".join(P.lignes_rythme(r, 9999, True))


def test_annales_apres_le_bloc_qui_termine_les_vitaux():
    """22/12/2026 : le jour des derniers vitaux, les annales remplissent le temps qui reste, après le bloc."""
    exos = [ex("v1", "proba", sc="A", t=60), an("a-24", "2023-24", "exam", t=40), an("a-23", "2022-23", "exam", t=40),
            an("a-blanc", "2025-26", "exam", t=40),      # dernière année : gardée pour l'examen blanc
            ex("t1", "topologie", sc="A", t=60)]
    d = {"annales_a_la_fin": True, "premier_passage": True, "minutes_exercices_jour": 150,
         "fin_par_matiere": {"proba": "2026-12-20", "topologie": "2026-12-30"}}
    vu = [res("2026-12-01", "t1")]
    p = P.plan_jour(ctx(exos, vu, dispo=d), D(2026, 12, 10))
    assert [e["id"] for e, _ in p["items"]] == ["v1", "a-24", "a-23"] and len(genres(p, "suite")) == 2
    t = texte(ctx(exos, vu, dispo=d), p)
    assert "### Annales, après le bloc" in t and "`a-24` annale 2023-24" in t and t.index("`v1`") < t.index("`a-24`")
    # un vital de la même matière ne tient pas dans la séance : les annales attendent
    reste = exos + [ex("v2", "proba", sc="B", t=140)]
    assert genres(P.plan_jour(ctx(reste, vu, dispo=d), D(2026, 12, 10)), "suite") == []


def test_examen_blanc_modelisation_examen_suppose_le_04_01():
    c = ctx(exos_blancs(), [], dispo=dispo_blanc())          # `examens` : 2027-01-04, pas de date propre pour la modélisation
    assert E.examen_matiere(c["dispo"], "modelisation") == D(2027, 1, 4)
    for j, attendu in ((30, False), (31, True), (1, True), (2, True)):
        d = D(2026, 12, 30) + dt.timedelta(j - 30) if j >= 30 else D(2027, 1, j)
        assert genres(P.plan_jour(c, d), "blanc")[:1] == (["m-exam"] if attendu else [])


def test_examen_blanc_presente_en_conditions_reelles_dans_now():
    c = ctx(exos_blancs(), [], dispo=dispo_blanc())
    p = P.plan_jour(c, D(2027, 1, 3))
    t = texte(c, p)
    assert ("### Examen blanc topologie 2023-24 : en conditions réelles, 2 h chronométrées, sans notes ni corrigé "
            "(examen le 2027-01-07)") in t
    assert "corrigée en séance : « regarde » ou Opus high (docs/PLAN.md)" in t
    assert "Examens blancs (de J-4 à J-2" in t and "aucun pour mesure" in t


# =================================================================== 3. veille d'examen
def dispo_veille(**kw):
    base = {"fin": "2027-01-10", "examens": "2027-01-11", "minutes_exercices_jour": 120,
            "examens_par_matiere": {"topologie": "2027-01-07"},
            "fin_par_matiere": {"topologie": "2027-01-06", "modelisation": "2027-01-03"},
            "exceptions": [{"type": "veille", "date": "2027-01-06", "matieres": ["topologie"]},
                           {"type": "veille", "date": "2027-01-10", "matieres": ["mesure", "proba"]}]}
    base.update(kw)
    return base


def test_veille_calendrier_partielle_et_totale():
    d = ctx([], dispo=dispo_veille())["dispo"]
    assert E.veille_matieres(d, D(2027, 1, 6)) == {"topologie"} and not E.veille_matieres(d, D(2027, 1, 5))
    i = E.jour_info(d, D(2027, 1, 6))
    assert i["veille"] == ["topologie"] and not i.get("veille_jour") and i["minutes_exercices"] == 120   # mesure, proba continuent
    i = E.jour_info(d, D(2027, 1, 10))
    assert i["veille_jour"] and i["minutes_exercices"] == 0 and not i["off"]          # toutes les matières actives en veille
    # sans `matieres` : toutes
    assert E.veille_matieres({"exceptions": [{"type": "veille", "date": "2027-01-06"}]}, D(2027, 1, 6)) == set(E.MATIERES)
    # une veille ne crée ni période ni jour off
    assert not E.jour_info(d, D(2027, 1, 10))["off"]


def test_veille_totale_aucun_exercice_et_capacite_nulle_pour_le_calibrage():
    exos = [ex("t1", "topologie"), ex("m1", "mesure"), ex("p1", "proba")]
    c = ctx(exos, [], dispo=dispo_veille(calibrer_exercices=True))
    p = P.plan_jour(c, D(2027, 1, 10))
    assert p["items"] == [] and p["minutes"] == 0 and p["info"]["veille_jour"]
    et = P._etats(exos, [], D(2027, 1, 5))
    sans = ctx(exos, [], dispo={**dispo_veille(calibrer_exercices=True), "exceptions": []})
    cap, cap0 = (P.bilan(x, D(2027, 1, 5), exos, et)["capacite"] for x in (c, sans))
    assert cap0 - cap == 120                  # le 10/01 seul : le 06/01 reste un jour de travail pour la mesure et la proba
    # le calibrage ne rend pas ses minutes à une veille totale
    assert P.bilan(c, D(2027, 1, 10), exos, P._etats(exos, [], D(2027, 1, 10)))["capacite"] == 0
    # du 05 au 09 sauf le 07 (examen de topologie) ; le 10 (veille totale) ne compte pas
    assert P.jours_travail(c["dispo"], D(2027, 1, 5), D(2027, 1, 10)) == 4
    assert P.jours_travail(c["dispo"], D(2027, 1, 5), D(2027, 1, 10), ["topologie"]) == 3   # la veille de topologie (06/01) non plus


def test_veille_partielle_la_matiere_n_a_aucun_exercice_les_autres_continuent():
    exos = [ex("t1", "topologie", sc="A"), ex("t2", "topologie", sc="A"), ex("m1", "mesure", sc="A"),
            an("t-exam", "2023-24", "exam", "topologie")]
    c = ctx(exos, [], dispo=dispo_veille(annales_a_la_fin=True, examens_blancs_dates=True,
                                          examens_par_matiere={"topologie": "2027-01-07"}))
    p = P.plan_jour(c, D(2027, 1, 6))
    assert {e["matiere"] for e, _ in p["items"]} == {"mesure"}                       # ni bloc, ni annale, ni blanc de topologie
    assert genres(p, "blanc") == []
    # la veille de topologie ne vaut pas pour le jour d'avant
    assert "topologie" in {e["matiere"] for e, _ in P.plan_jour(c, D(2027, 1, 5))["items"]}


def notions_veille():
    n = {}
    for i, m in (("t-n1", "topologie"), ("t-n2", "topologie"), ("m-n1", "mesure")):
        n[i] = T.notion(i, "Chapitre 1 - X", "1.1", m)
    comp = {"notions": {"t-n1": {"niveau": "fragile", "vision": "confond ouvert et boule", "maj": "2026-12-10"},
                        "t-n2": {"niveau": "tenue", "maj": "2026-12-10"},
                        "m-n1": {"niveau": "inconnue", "maj": "2026-12-10"}}}
    return n, comp


def test_veille_now_section_notions_anki_et_consigne():
    n, comp = notions_veille()
    c = ctx([ex("m1", "mesure")], [], dispo=dispo_veille(), notions=n, comprehension=comp)
    t = texte(c, P.plan_jour(c, D(2027, 1, 6)))
    sec = t.split("## Veille d'examen")[1].split("\n## ")[0]
    assert "Topologie (examen le 2027-01-07)" in t and "Aucun exercice nouveau" in sec
    assert "`t-n1`" in sec and "t-n2" not in sec and "m-n1" not in sec              # seulement À consolider de topologie
    assert "matieres/topologie/methodes.yaml" in sec and "erreurs" in sec and "méthodes" in sec
    assert '`"deck:tg::Maths::L3 Paris Cité::Topologie" -is:suspended`' in sec


def test_veille_totale_now_compact_sans_exercice_ni_cours():
    n, comp = notions_veille()
    c = ctx([ex("m1", "mesure")], [], dispo=dispo_veille(), notions=n, comprehension=comp)
    p = P.plan_jour(c, D(2027, 1, 10))
    lignes = P.rediger(c, p, P.anki(c, p))
    t = "\n".join(lignes)
    assert lignes[0].endswith("(veille d'examen)") and "Aucun exercice nouveau aujourd'hui." in t
    assert "## Veille d'examen : Mesure (examen le 2027-01-11) ; Probabilités (examen le 2027-01-11)" in t
    assert "`m-n1`" in t and "## Exercices" not in t and "## Cours" not in t
    assert "Probabilités 5" in t and "Mesure et intégration" in t
    assert len(lignes) < 60


def test_veille_check_dispo(tmp_path):
    import check as C
    (tmp_path / "state").mkdir()
    for m in E.MATIERES:
        (tmp_path / "matieres" / m).mkdir(parents=True)
    ecrire = lambda chemin, d: (tmp_path / chemin).write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")  # noqa: E731
    ecrire("state/resultats.yaml", [])
    ecrire("state/dispo.yaml", ctx([], dispo=dispo_veille())["dispo"])
    assert C.verifier(tmp_path) == []
    ecrire("state/dispo.yaml", ctx([], dispo=dispo_veille(exceptions=[{"type": "veille", "date": "2027-01-06",
                                                                       "matieres": ["algebre"]}]))["dispo"])
    assert any("matière inconnue (algebre)" in x for x in C.verifier(tmp_path))
    ecrire("state/dispo.yaml", ctx([], dispo=dispo_veille(exceptions=[{"type": "veille", "date": "pas une date"}]))["dispo"])
    assert any("state/dispo.yaml" in x for x in C.verifier(tmp_path))


def test_check_intuition(tmp_path):
    import check as C
    (tmp_path / "state").mkdir()
    for m in E.MATIERES:
        (tmp_path / "matieres" / m).mkdir(parents=True)
    ecrire = lambda chemin, d: (tmp_path / chemin).write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")  # noqa: E731
    ecrire("state/dispo.yaml", ctx([])["dispo"])
    ecrire("state/resultats.yaml", [])
    e = {**ex("p1", "proba"), "sources": [{}]}
    e.pop("matiere")
    ecrire("matieres/proba/exercices.yaml", [e])
    assert C.verifier(tmp_path) == []                                            # fichier absent : valide
    ecrire("state/intuition.yaml", {})
    assert C.verifier(tmp_path) == []                                            # fichier vide : valide
    ecrire("state/intuition.yaml", {"proba": [{"id": "p1", "raison": "pourquoi"}]})
    assert C.verifier(tmp_path) == []
    cas = [({"proba": [{"id": "inconnu", "raison": "r"}]}, "exercice inconnu"),
           ({"mesure": [{"id": "p1", "raison": "r"}]}, "est un exercice de proba, pas de mesure"),
           ({"proba": [{"id": "p1", "raison": ""}]}, "sans raison"),
           ({"proba": [{"id": "p1", "raison": "r"}, {"id": "p1", "raison": "r"}]}, "en double"),
           ({"algebre": [{"id": "p1", "raison": "r"}]}, "matière inconnue"),
           ({"proba": [{"raison": "r"}]}, "sans id")]
    for donnees, attendu in cas:
        ecrire("state/intuition.yaml", donnees)
        assert any(attendu in x for x in C.verifier(tmp_path)), attendu


def test_paquets_anki_suivent_anki_py():
    import pytest
    A = pytest.importorskip("anki")             # genanki absent : test sauté
    assert P.PAQUETS_ANKI == A.MATIERES


def test_matieres_du_jour_restreint_le_bloc_ce_jour_la_seulement():
    # 17/12/2026 : l'utilisateur ne veut pas de modélisation ce jour-là ; le plan choisit parmi les matières permises
    exos = [ex("mo1", "modelisation", sc="A", t=60), ex("mo2", "modelisation", sc="A", t=60),
            ex("mo3", "modelisation", sc="A", t=60), ex("t1", "topologie", sc="A"), ex("m1", "mesure", sc="A")]
    dispo = {"calibrer_exercices": True, "rotation_ponderee": True,
             "matieres_du_jour": {"2026-12-17": ["topologie", "mesure"]}}
    c = ctx(exos, [], dispo=dispo)
    assert {e["matiere"] for e, _ in P.plan_jour(c, D(2026, 12, 17))["items"]} <= {"topologie", "mesure"}
    assert "modelisation" in {e["matiere"] for e, _ in P.plan_jour(c, D(2026, 12, 16))["items"]}
