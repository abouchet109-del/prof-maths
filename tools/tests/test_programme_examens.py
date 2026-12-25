"""23/12/2026 : programme des examens d'abord (tous les TD), date cible, bonus et cartes hors programme ensuite,
reprise du cours au programme chaque jour."""
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import check as C  # noqa: E402
import plan as P  # noqa: E402
import pytest  # noqa: E402
import reprise as R  # noqa: E402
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
    assert [n["id"] for n in q["notions"]] == ["n0", "n1", "n2"] and q["demos"] == {"n0"}      # 6 notions / 2 jours
    assert questions(d=D(2026, 11, 23)) == {}


def test_question_tenue_seulement_sur_preuve_recente_et_ancienne_alternee():
    def e(niveau, jour):
        return {"niveau": niveau, "maj": jour, "preuves": [{"date": jour, "source": "cours", "verdict": "juste"}]}
    q = questions({"n0": e("tenue", "2026-11-25"), "n1": e("tenue", "2026-11-10"), "n2": e("fragile", "2026-11-26")})
    assert q["tenues"] == 1 and q["reste"] == 5 and q["vues"] == 3
    assert [n["id"] for n in q["ordre"]] == ["n2", "n1", "n3", "n4", "n5", "n0"]      # ancienne, nouvelle, …, tenue en dernier
    assert [n["id"] for n in q["notions"]] == ["n1", "n2", "n3"]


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
