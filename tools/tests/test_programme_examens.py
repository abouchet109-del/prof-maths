"""23/12/2026 : programme des examens d'abord (tous les TD), date cible, bonus et cartes hors programme ensuite,
reprise du cours au programme chaque jour."""
import argparse
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import check as C  # noqa: E402
import plan as P  # noqa: E402
import pytest  # noqa: E402
import reprise as R  # noqa: E402
import resultat as RES  # noqa: E402
import yaml  # noqa: E402
import test_regles as T  # noqa: E402

D = dt.date
DEDANS, DEHORS = "Chapitre 1 - A > 1.1 X", "Chapitre 3 - B > 3.1 Y"
REGLES = {"tous_les_td": True, "bonus_vitaux": True, "premier_passage": True, "calibrer_exercices": True,
          "annales_a_la_fin": True, "fin_programme": ["2026-12-01", "2026-12-05"]}


def td(id, imp, sc=DEDANS, etab="paris-cite", t=20):
    return T.ex(id, "topologie", sc=sc, imp=imp, t=t, type_source="td", sources=[{"etab": etab}])


def monde(resultats=(), **dispo):
    exos = [td("exo", "exotique"), td("sec-uvsq", "secondaire", etab="uvsq"), td("vital", "vital"),
            td("dehors-vital", "vital", DEHORS), td("dehors-sec", "secondaire", DEHORS)]
    return P.td_au_programme(T.ctx(exos, resultats, dispo={**REGLES, **dispo}, avancement={"topologie": DEDANS}))


def test_td_exotique_au_programme_devient_obligatoire_sans_toucher_la_fiche():
    c = monde()
    e = {x["id"]: x for x in c["exercices"]}
    assert (e["exo"]["importance"], e["exo"]["importance_fiche"]) == ("important", "exotique")
    assert e["sec-uvsq"]["importance"] == "secondaire" and e["dehors-sec"]["importance"] == "secondaire"
    assert {x["id"]: x for x in monde(tous_les_td=False)["exercices"]}["exo"]["importance"] == "exotique"


def test_bonus_seulement_quand_le_programme_est_vu():
    p = P.plan_jour(monde(minutes_exercices_jour=20), D(2026, 11, 24))
    assert T.ids(p) == ["vital"] and not p["programme_fini"]        # `exo` attend : pas de bonus
    c = monde([T.res("2026-11-23", "vital"), T.res("2026-11-23", "exo")])
    p = P.plan_jour(c, D(2026, 11, 24))
    assert p["programme_fini"] and [(e["id"], g) for e, g in p["items"]] == [("dehors-vital", "bonus")]
    assert P.bilan(c, D(2026, 11, 24), p["exos"], p["etats"])["total"] == 0        # hors charge


def test_exercices_laisses_en_dernier():
    """01/01/2027 (demande de l'utilisateur) : les moins utiles pour les annales, après tout le programme, avant le bonus."""
    c = monde(en_dernier=["exo"], minutes_exercices_jour=60)
    assert {x["id"]: x for x in c["exercices"]}["exo"]["importance"] == "exotique"          # ni objectif ni charge
    p = P.plan_jour(c, D(2026, 11, 24))
    assert [(e["id"], g) for e, g in p["items"]] == [("vital", "bloc"), ("exo", "bonus"), ("dehors-vital", "bonus")]
    vu = P.plan_jour(monde([T.res("2026-11-23", "exo")], en_dernier=["exo"], minutes_exercices_jour=60), D(2026, 11, 24))
    assert T.ids(vu) == ["vital", "dehors-vital"]


def test_date_cible_calibre_puis_repli():
    dispo = {"minutes_exercices_jour": 10}
    c = monde(**dispo)
    exos = c["exercices"]

    def besoin(d):
        return P.bilan(c, d, exos, P._etats(exos, [], d, True))["besoin_jour"]
    assert besoin(D(2026, 12, 1)) == 40           # tout le programme (2 x 20 min) le jour même
    assert besoin(D(2026, 12, 2)) == 10           # date passée : repli au 05/12, 4 jours
    assert P.cible_programme(c["dispo"], D(2026, 12, 6)) is None


def notion(i, sc=DEDANS, m="topologie", type="theoreme"):
    ch, s = sc.split(" > ")
    return {"id": i, "titre": i, "matiere": m, "chapitre": ch, "sous_chapitre": s, "type": type}


def questions(comp=None, d=D(2026, 11, 30), n=6):
    c = monde(reprise_cours={"debut": "2026-11-24", "apres": 2})
    c["notions"] = {x["id"]: x for x in [notion(f"n{k}") for k in range(n)] + [notion("loin", DEHORS)]}
    c["cartes"] = [{"id": "k", "notion": "n0", "recto": "Preuve : Thm 1", "tags": ["theoreme"]}]
    c["comprehension"] = {"notions": comp or {}}
    return P.reprise_cours(c, {"date": d, "info": P.info_seance(c["dispo"], d)})


def test_questions_reparties_jusqu_a_la_cible_programme_seulement():
    q = questions()
    assert len(q["notions"]) == 6 and q["demos"] == {"n0"}      # 6 notions, 1 réussie sur 2 faute de recul, 2 jours
    assert questions(d=D(2026, 11, 23)) == {}


def test_question_tenue_seulement_sur_preuve_recente_et_ancienne_alternee():
    def e(niveau, jour):
        return {"niveau": niveau, "maj": jour, "preuves": [{"date": jour, "source": "cours", "verdict": "juste"}]}
    q = questions({"n0": e("tenue", "2026-11-25"), "n1": e("tenue", "2026-11-10"), "n2": e("fragile", "2026-11-26")})
    assert q["tenues"] == 1 and q["reste"] == 5 and q["vues"] == 3
    assert [n["id"] for n in q["ordre"]] == ["n3", "n1", "n4", "n2", "n5", "n0"]      # 3 jamais vues, 2 à retenir : au prorata ; tenue en dernier
    assert {n["id"] for n in q["notions"]} == {"n1", "n2", "n3", "n4", "n5"}


def test_nombre_du_jour_suit_le_taux_de_reussite_et_les_jours_manques():
    """26/12/2026 (demande de l'utilisateur) : tout tenu à l'échéance, même avec des ratés ou un jour sans rien."""
    p = lambda i, j, v: {i: {"niveau": "tenue", "preuves": [{"date": j, "source": "cours", "verdict": v}]}}  # noqa: E731
    seuls = {f"n{k}": [f"n{k}"] for k in range(40)}
    justes, faux = ({k: x for i in seuls for k, x in p(i, "2026-11-25", v).items()} for v in ("juste", "partiel"))
    assert P.taux_tenue({}, seuls, "2026-11-24") == 0.5
    assert P.taux_tenue(justes, seuls, "2026-11-24") == 0.9 and P.taux_tenue(faux, seuls, "2026-11-24") == 0.4
    assert P.taux_tenue(justes, seuls, "2026-11-26") == 0.5                       # d'avant la reprise : pas compté
    tot, tard = (len(questions(d=D(2026, 11, j), n=40)["notions"]) for j in (26, 28))
    assert tot < tard                                                              # deux jours sans rien : le reste monte
    fait = {k: x for i in ("n0", "n1", "n2") for k, x in p(i, "2026-11-26", "juste").items()}
    assert len(questions(fait, d=D(2026, 11, 26), n=40)["notions"]) < tot          # déjà fait aujourd'hui : déduit


def test_cours_etale_jusqu_a_l_examen_de_chaque_matiere():
    """26/12/2026 (choix de l'utilisateur) : topologie finie pour son examen, les autres ensuite."""
    dispo = {**monde()["dispo"], "exceptions": [{"type": "veille", "date": "2026-12-06", "matieres": ["topologie"]},
                                                {"type": "veille", "date": "2026-12-10", "matieres": ["mesure"]}],
             "examens_par_matiere": {"topologie": "2026-12-07", "mesure": "2026-12-11"}, "fin": "2026-12-11",
             "fin_par_matiere": {"topologie": "2026-12-06", "mesure": "2026-12-10"}}
    d = D(2026, 12, 1)
    assert (P.jours_cours(dispo, d, "topologie"), P.jours_cours(dispo, d, "mesure")) == (5, 8)      # veilles exclues
    nb, parts = P.parts_du_jour(dispo, d, {"topologie": 20, "mesure": 60, "proba": 0})
    assert nb == 10 and parts == {"topologie": 4.0, "mesure": 6.0}
    nb, parts = P.parts_du_jour(dispo, d, {"topologie": 50, "mesure": 8, "proba": 0})
    assert nb == 10 and parts["topologie"] == 10 and parts["mesure"] < 1           # la première échéance commande
    assert P.parts_du_jour(dispo, D(2026, 12, 7), {"topologie": 0, "mesure": 6})[1] == {"mesure": 2.0}


def test_notion_utilisee_en_passant_notee_a_part(tmp_path):
    """26/12/2026 (demande de l'utilisateur) : relecture toutes les 5 réponses, sans fausser le plan."""
    f, jour, c = tmp_path / "comprehension.yaml", D(2026, 11, 30), monde(reprise_cours={"debut": "2026-11-24", "apres": 2})
    f.write_text("style: []\nnotions:\n  t:\n    niveau: tenue\n    maj: '2026-11-28'\n    preuves:\n"
                 "    - {date: '2026-11-28', source: cours, verdict: juste, extrait: x}\n", encoding="utf-8")
    c["notions"] = {i: notion(i) for i in ("t", "neuve", "jumelle")}
    c["notions"]["jumelle"]["meme_que"], c["notions"]["t"]["meme_que"] = ["t"], ["jumelle"]
    lu = lambda: yaml.safe_load(f.read_text(encoding="utf-8"))["notions"]  # noqa: E731
    for k in range(8):                                          # la vraie question n'est jamais chassée par les annexes
        assert R.noter_annexe(f, c, "jumelle", "juste", f"en passant {k}", jour)["id"] == "t"
    assert lu()["t"]["niveau"] == "tenue" and len(lu()["t"]["preuves"]) == 6 and lu()["t"]["preuves"][0]["source"] == "cours"
    R.noter_annexe(f, c, "neuve", "juste", "s'en sert bien", jour)
    c["comprehension"] = {"notions": lu()}
    q = P.reprise_cours(c, {"date": jour, "info": P.info_seance(c["dispo"], jour)})
    assert q["statuts"]["neuve"] == "jamais vue" and q["tenues"] == 1                    # elle reste à poser
    assert P.taux_tenue(lu(), {"t": ["t"], "neuve": ["neuve"]}, "2026-11-24") == 6 / 11  # une seule question posée, réussie
    texte = "\n".join(R.lignes_suite(c, jour))
    assert "en passant le 2026-11-30 (juste) : s'en sert bien" in texte and "5 dernières réponses" in texte
    R.noter_annexe(f, c, "t", "faux", "l'énonce à l'envers", jour, confusion="sens inversé")
    assert lu()["t"]["niveau"] == "fragile" and lu()["t"]["confusions"][0]["statut"] == "ouverte"
    with pytest.raises(ValueError, match="confusion"):
        R.noter_annexe(f, c, "t", "juste", "x", jour, confusion="y")


def test_bord_compte_ce_qui_a_ete_pose_et_pas_la_liste_du_matin():
    """26/12/2026 (demande de l'utilisateur) : la séance annonçait 9 notions restantes au lieu de 4."""
    d = D(2026, 11, 30)
    c = monde([{"exercice": "exo", "resultat": "reussi", "date": d}], reprise_cours={"debut": "2026-11-24", "apres": 2},
              journee={"des": "2026-11-30", "anki": 40, "cours": 75, "exercices": 150, "reprises": 90})
    c["notions"] = {x["id"]: x for x in [notion(f"n{k}") for k in range(6)]}
    p = [{"date": str(d), "source": "cours", "verdict": "juste", "extrait": "x"}]
    c["comprehension"] = {"notions": {"n5": {"niveau": "tenue", "preuves": p}, "n4": {"niveau": "fragile", "preuves": p}}}
    c["now"] = f"# NOW — séance lun. {d}\n- [ ] `exo` Titre\n- [ ] `vital` Titre\n"
    t = "\n".join(R.lignes_bord(c, d))
    assert "2 notions posées" in t and "Anki 40 min" in t and "exercices 2 h 30" in t
    assert "1 enregistrés aujourd'hui, 1 du plan" in t and "`vital`" in t and "`exo`" not in t
    assert "Règles, à appliquer" in t
    assert P.journee_type(c["dispo"], D(2026, 11, 29)) == ""                    # pas avant la date demandée


def test_groupe_note_tenu_dit_les_morceaux_qui_manquent(tmp_path):
    f = tmp_path / "comprehension.yaml"
    f.write_text("style: []\nnotions:\n  z: {niveau: fragile, preuves: []}\n", encoding="utf-8")
    c = monde()
    c["notions"] = {i: notion(i) for i in ("a", "a-demo", "b")}
    c["notions"]["a-demo"]["avec"] = "a"
    jour = D(2026, 11, 30)
    assert R.noter_groupe(f, c, "a", "tenue", "énoncé et sens", jour) == ["a-demo"]
    with pytest.raises(ValueError, match="même question"):
        R.noter_groupe(f, c, "a", "tenue", "x", jour, couvre=["b"])
    assert R.noter_groupe(f, c, "a", "tenue", "avec la démo", jour, couvre=["a-demo"]) == []
    assert yaml.safe_load(f.read_text(encoding="utf-8"))["notions"]["a-demo"]["niveau"] == "tenue"


def test_meme_notion_sous_deux_noms_posee_une_fois_et_fragile_d_hier_attend():
    """26/12/2026 : la séance avait redemandé la séparation (démo à part) et la tribu (mesure et proba)."""
    ns = {i: notion(i) for i in ("a", "a-demo", "b", "b-jumelle", "c", "d", "e")}
    ns["a-demo"].update(avec="a", type="demonstration")
    ns["b"]["meme_que"], ns["b-jumelle"]["meme_que"] = ["b-jumelle"], ["b"]
    assert P.groupes_notions(ns, list(ns)) == {"a": ["a", "a-demo"], "b": ["b", "b-jumelle"], "c": ["c"], "d": ["d"], "e": ["e"]}
    assert P.groupes_notions(ns, ["b-jumelle"]) == {"b-jumelle": ["b-jumelle"]}       # l'autre matière n'est plus au programme
    c = monde(reprise_cours={"debut": "2026-11-24", "apres": 2})
    e = lambda niveau, jour: {"niveau": niveau, "maj": jour, "preuves": [{"date": jour, "source": "cours"}]}  # noqa: E731
    c["notions"], c["comprehension"] = ns, {"notions": {"a": e("tenue", "2026-11-28"), "c": e("fragile", "2026-11-29")}}
    d = D(2026, 11, 30)
    q = P.reprise_cours(c, {"date": d, "info": P.info_seance(c["dispo"], d)})
    assert (q["total"], q["tenues"]) == (5, 0) and "a" in q["avec_demo"]      # la démo n'est pas tenue : le groupe non plus
    c["comprehension"]["notions"]["a-demo"] = e("tenue", "2026-11-28")
    q = P.reprise_cours(c, {"date": d, "info": P.info_seance(c["dispo"], d)})
    assert q["tenues"] == 1 and q["jamais"] == 3
    assert [n["id"] for n in q["ordre"]] == ["b", "d", "e", "c", "a"]      # fragile de la veille après les nouvelles


def test_ratee_aujourd_hui_revient_apres_le_reste_pas_dans_la_part_du_jour():
    q = questions({"n0": {"niveau": "fragile", "preuves": [{"date": "2026-11-30"}]}}, n=3)
    assert [n["id"] for n in q["ordre"]] == ["n1", "n2", "n0"] and q["statuts"]["n0"] == "ratée aujourd'hui"


ENTETE = "# en-tête gardé\nnotions:\n  a:\n    niveau: fragile\n    confusions:\n    - {date: 2026-11-01, texte: x, statut: ouverte}\n" \
    "    preuves: []\n    maj: '2026-11-01'\nstyle: []\n"


def test_noter_ajoute_une_preuve_et_respecte_les_regles(tmp_path):
    f = tmp_path / "comprehension.yaml"
    f.write_text(ENTETE, encoding="utf-8")
    with pytest.raises(ValueError, match="confusion ouverte"):
        R.noter(f, {"a"}, "a", "tenue", "énoncé juste", D(2026, 11, 30))
    assert f.read_text(encoding="utf-8") == ENTETE
    c = R.noter(f, {"a"}, "a", "tenue", "énoncé juste", D(2026, 11, 30), reparee=True)
    assert (c["niveau"], c["preuves"][-1]["verdict"]) == ("tenue", "juste")
    R.noter(f, {"a", "b"}, "b", "fragile", "oublie complet", D(2026, 11, 30), confusion="complet/fermé")
    texte = f.read_text(encoding="utf-8")
    assert texte.startswith("# en-tête gardé\n")
    assert C.verifier_comprehension(yaml.safe_load(texte), {"a": 1, "b": 1}, {}, D(2026, 11, 30)) == []
    with pytest.raises(ValueError, match="inconnue"):
        R.noter(f, {"a"}, "z", "fragile", "x", D(2026, 11, 30))


def test_apres_la_cible_rythme_fixe():
    assert len(questions(d=D(2026, 12, 8))["notions"]) == 2


def test_jour_allege_jamais_releve_par_le_calibrage():
    exc = {"type": "quota", "du": "2026-11-30", "au": "2026-11-30", "minutes_exercices_jour": 40}
    es = [{**td(f"e{i}", "vital"), "ordre": i} for i in range(40)]
    def minutes(**x):
        ctx = monde(calibrer_exercices=True, minutes_exercices_max=600, exceptions=[{**exc, **x}])
        ctx["exercices"] = es
        return P.plan_jour(ctx, D(2026, 11, 30))["minutes"]
    assert minutes() > 40 >= minutes(plafond=True) > 0


def test_page_du_corrige_affichee_et_origine_signalee():
    ref = {"fichier": "m/corriges.pdf", "page": 3}
    assert P._corrige({"corrige": {"statut": "verifie", "ref": ref}}) == " · corrigé : m/corriges.pdf p.3 (par Claude, à confirmer)"
    assert P._corrige({"corrige": {"statut": "officiel", "ref": {**ref, "page": None}}}) == " · corrigé : m/corriges.pdf"
    assert P._corrige({"corrige": {"statut": "absent", "ref": None}}) == ""


def test_relier_ne_touche_que_le_corrige_et_jamais_un_officiel(tmp_path):
    import corriges
    f = tmp_path / "exercices.yaml"
    a = "- id: a\n  titre: x\n  corrige:\n    statut: absent\n    ref: null\n  qualite_extraction: ok\n"
    b = "- id: b\n  corrige:\n    statut: officiel\n    ref:\n      fichier: o.pdf\n      page: 1\n"
    f.write_bytes((a + b).replace("\n", "\r\n").encode())
    for page in (2, 5):          # relançable : la page se met à jour
        assert corriges.relier(f, {"a": page}, "c.pdf") == ["a"]
    texte = f.read_bytes().decode()
    assert "\n" not in texte.replace("\r\n", "") and texte.replace("\r\n", "\n").endswith(b)
    assert yaml.safe_load(texte)[0]["corrige"] == {"statut": "verifie", "ref": {"fichier": "c.pdf", "page": 5}}
    with pytest.raises(SystemExit):
        corriges.relier(f, {"b": 1}, "c.pdf")


def test_enonce_absent_de_ce_pc_renvoie_au_corrige_officiel(tmp_path, monkeypatch):
    """25/12/2026 : pas de lien mort vers un énoncé que ce PC n'a pas, si le corrigé officiel est là."""
    monkeypatch.setattr(P.E, "RACINE", tmp_path)
    td = tmp_path / "bibliotheque" / "td"
    td.mkdir(parents=True)
    e = {"sources": [{"fichier": "td/td1.pdf", "page": 1, "numero": "Ex 4"}],
         "corrige": {"statut": "officiel", "ref": {"fichier": "td/td1-corrige.pdf", "page": None}}}
    assert P._source(e) == "td/td1.pdf p.1 (Ex 4)"            # ni l'un ni l'autre : référence habituelle
    (td / "td1-corrige.pdf").touch()
    assert P._source(e) == "énoncé dans le corrigé (Ex 4 ; td/td1.pdf absent de ce PC)"
    assert P._source({**e, "corrige": {**e["corrige"], "statut": "verifie"}}) == "td/td1.pdf p.1 (Ex 4)"
    (td / "td1.pdf").touch()
    assert P._source(e) == "td/td1.pdf p.1 (Ex 4)"


def test_point_de_methode_acquis_seulement_a_froid_et_pose_apres_le_cours(tmp_path):
    """25/12/2026 : créé le 24 ; le jour même il n'est pas posé ; aidé puis juste le même jour ne suffit pas."""
    f, exos = tmp_path / "points.yaml", {"vital": {"matiere": "topologie"}}
    c = monde(reprise_cours={"debut": "2026-11-24", "apres": 2})
    lire = lambda: yaml.safe_load(f.read_text(encoding="utf-8"))  # noqa: E731
    assert R.ajouter_point(f, exos, "vital", "retirer les pairs", D(2026, 11, 24), "Q2")["id"] == "pt-001"
    for mauvais in (("vital", "retirer les pairs"), ("absent", "x")):
        with pytest.raises(ValueError):
            R.ajouter_point(f, exos, *mauvais, D(2026, 11, 24))
    c["points"] = lire()
    assert P.points_du_jour(c, D(2026, 11, 24)) == [] and len(P.points_du_jour(c, D(2026, 11, 25))) == 1
    assert R.noter_point(f, "pt-001", "juste", "aidé", D(2026, 11, 25), aide=True)["essais"][-1]["verdict"] == "partiel"
    assert R.noter_point(f, "pt-001", "juste", "vient d'être aidé", D(2026, 11, 25))["statut"] == "ouvert"
    assert R.noter_point(f, "pt-001", "juste", "seul, à froid", D(2026, 11, 26))["statut"] == "acquis"
    c["points"] = lire()
    assert P.points_du_jour(c, D(2026, 11, 27)) == [] and C.verifier_points(lire(), exos) == []
    assert R.noter_point(f, "pt-001", "faux", "oublié", D(2026, 11, 28))["statut"] == "ouvert"
    assert C.verifier_points([{**lire()[0], "statut": "acquis"}], exos)          # acquis sur un essai faux : refusé
    c["points"] = lire()
    L = P.rediger(c, p := P.plan_jour(c, D(2026, 11, 30)), P.anki(c, p))
    titres = [x for x in L if x.startswith("## ")]
    i = next(k for k, x in enumerate(titres) if x.startswith("## Après le cours"))
    assert titres[i - 1].startswith(("## Reprise du cours", "## Cours"))


def test_cours_rate_dans_un_exercice_pose_en_premier_puis_rentre_dans_le_rang():
    c = lambda *preuves, statut="ouverte": {"confusions": [{"date": "2026-11-25", "texte": "x", "statut": statut}],  # noqa: E731
                                            "preuves": [{"date": d, "source": s} for d, s in preuves]}
    ex, cours = ("2026-11-25", "exercice"), ("2026-11-25", "cours")
    assert P.cours_rate_en_exercice(c(ex), "2026-11-24") and P.cours_rate_en_exercice(c(cours, ex), "2026-11-24")
    assert not P.cours_rate_en_exercice(c(cours), "2026-11-24")                          # confusion vue au cours : rotation
    assert not P.cours_rate_en_exercice(c(ex, ("2026-11-26", "cours")), "2026-11-24")    # déjà reposée depuis
    assert not P.cours_rate_en_exercice(c(ex), "2026-11-26")                             # d'avant la reprise de cours
    assert not P.cours_rate_en_exercice(c(ex, statut="reparee"), "2026-11-24") and not P.cours_rate_en_exercice(None, "x")


def test_confusion_de_cours_notee_pendant_un_exercice(tmp_path):
    f = tmp_path / "c.yaml"
    f.write_text("style: []\nnotions:\n  n-a: {niveau: fragile, preuves: []}\n", encoding="utf-8")
    c = R.noter(f, {"n-a": {}}, "n-a", "fragile", "dit que", D(2026, 11, 25), confusion="confond", exercice="vital")
    assert c["preuves"][-1]["exercice"] == "vital" and P.cours_rate_en_exercice(c, "2026-11-24")


def test_points_de_methode_sans_fin():
    """25/12/2026 : jamais à court ; un point acquis ou juste du jour ne revient qu'après tous les autres."""
    p = lambda i, essais=(), statut="ouvert", cree="2026-11-20": {  # noqa: E731
        "id": i, "exercice": "vital", "matiere": "topologie", "point": i, "cree": cree, "statut": statut,
        "essais": [{"date": d, "verdict": v} for d, v in essais]}
    c, d = monde(), D(2026, 11, 25)
    c["points"] = [p("pt-001", [("2026-11-21", "juste")], "acquis"), p("pt-002", [("2026-11-25", "partiel")]),
                   p("pt-003", cree="2026-11-25"), p("pt-004"), p("pt-005", [("2026-11-25", "faux"), ("2026-11-25", "juste")])]
    ids = lambda ps: [x["id"] for x in ps]  # noqa: E731
    assert ids(P.points_sans_fin(c, d)) == ["pt-004", "pt-003", "pt-002", "pt-001", "pt-005"]
    assert ids(P.points_du_jour(c, d)) == ["pt-004"]
    L = "\n".join(R.lignes_points(c, d, sans_fin=True, nb=2, sauf=["pt-004", "pt-003"]))
    assert "pt-002" in L and "pt-001" in L and "pt-004" not in L
    assert "pt-004" in "\n".join(R.lignes_points(c, d, sans_fin=True, sauf=ids(c["points"])))      # reprend du début


def test_retirer_un_exercice_jamais_commence_le_remet_au_plan(tmp_path, monkeypatch):
    # 02/01/2027 : pro-td1-ex06, noté `non_fait` « pas commencé » le 07/11, passait pour vu et n'est jamais revenu
    (tmp_path / "state").mkdir()
    f = tmp_path / "state" / "resultats.yaml"
    lignes = [{"date": "2026-11-07", "exercice": "exo", "resultat": "non_fait", "palier_aide": 0, "note": "pas commencé"},
              {"date": "2026-11-07", "exercice": "vital", "resultat": "aide", "palier_aide": 2, "note": None}]
    f.write_text(yaml.safe_dump(lignes, allow_unicode=True), encoding="utf-8")
    monkeypatch.setattr(RES.E, "RACINE", tmp_path)
    appel = lambda i: RES.retirer(argparse.Namespace(exercice=i, date="2026-11-07"))  # noqa: E731
    assert appel("vital") == 1 and len(yaml.safe_load(f.read_text(encoding="utf-8"))) == 2      # travaillé : on n'y touche pas
    assert appel("exo") == 0
    reste = yaml.safe_load(f.read_text(encoding="utf-8"))
    assert [r["exercice"] for r in reste] == ["vital"]
    c = monde(lignes)
    etats = lambda rs: P._etats(c["exercices"], rs, D(2026, 12, 1), True)["exo"]["etat"]  # noqa: E731
    assert etats(lignes) == "maitrise" and etats(reste) == "jamais"
