"""Module Anki « Vertes du jour » (26/12/2026) : la partie sans Anki."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "anki" / "module_vertes"))
import vertes as V  # noqa: E402


def test_un_paquet_par_chapitre_et_exercices_a_part():
    b = V.BASE
    v = V.voulus([f"{b}::Topologie::Chapitre 1 - Espace métrique::Cours", f"{b}::Topologie::Chapitre 1 - Espace métrique",
                  f"{b}::Topologie::Chapitre 1 - Espace métrique::Exercices", "tg::Maths::2ere année ECG::Chapitre 1"])
    assert [n for n in v if n.startswith(V.VERTES)] == ["Vertes du jour::Topologie::Chapitre 1 - Espace métrique"]
    assert [n for n in v if n.startswith(f"{V.EXERCICES}::Topologie::")] == [          # 31/12 : par matière puis par état
        f"Exercices du jour::Topologie::{e}" for e in ("1 Bleus", "2 À revoir", "3 Verts", "4 Plus tard")]
    assert sum(n.startswith(V.EXERCICES) for n in v) == 4 * len(V.MATIERES)
    assert not any(n.startswith(V.ROUGES) for n in v)                         # 27/12 : plus de paquet à part
    assert all(V.BASE in r and "-is:suspended" in r for rs in v.values() for r in rs)     # L3 seulement
    cours = v["Vertes du jour::Topologie::Chapitre 1 - Espace métrique"][0]
    assert "-(tag:exercice" in cours and "is:due" in cours and "is:learn" not in cours     # vertes et en apprentissage


def test_examen_le_plus_proche_d_abord_chapitre_entier_sans_demos():
    """27/12/2026 (demandes de l'utilisateur) : sans les démos ; un chapitre entamé par le programme est donné en entier, le
    hors programme à la fin ; un chapitre entièrement hors programme va sous « Après les examens »."""
    b = V.BASE
    noms = [f"{b}::Topologie::Ch 1", f"{b}::Topologie::Ch 3", f"{b}::Mesure et intégration::Ch 1"]
    prog = {"examens": {"Topologie": "2027-01-07", "Modélisation": "2027-01-11", "Mesure et intégration": "2027-01-12",
                        "Probabilités 5": "2027-01-13"}, "hors": {"Topologie::Ch 3": "tout", "Mesure et intégration::Ch 1": [11, 12]}}
    v = V.voulus(noms, prog, "2026-12-27")
    assert {n for n in v if n.startswith(V.VERTES)} == {
        "Vertes du jour::1 Topologie::Ch 1", "Vertes du jour::3 Mesure::Ch 1",
        "Vertes du jour::Après les examens::Topologie::Ch 3"}
    programme, fin = v["Vertes du jour::3 Mesure::Ch 1"]
    assert programme.endswith(" -nid:11,12") and fin.endswith(" nid:11,12")
    assert all(f"-{V.DEMO}" in r for n, rs in v.items() if not n.startswith(V.EXERCICES) for r in rs)
    apres = V.voulus(noms, prog, "2027-01-07")                                     # examen passé : la matière va à la fin
    assert "Exercices du jour::1 Modélisation::3 Verts" in apres
    assert "Vertes du jour::Après les examens::Topologie::Ch 1" in apres


def test_exercices_au_programme_seulement():
    """01/01/2027 (demande de l'utilisateur) : harness par l'exercice, anciennes cartes par `anciens_exercices.yaml` ; sans fiche : gardée."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import anki_connect as AC
    exos = [{"id": f"e{k}", "matiere": "topologie", "sous_chapitre": f"Chapitre {k} - X > {k}.1 A"} for k in (1, 2, 3)]
    ctx = {"exercices": exos, "avancement": {"topologie": "Chapitre 2 - X > 2.1 A"}, "dispo": {},
           "cartes": [{"id": "ex-e1", "exercice": "e1"}, {"id": "ex-e3", "exercice": "e3"}]}
    infos = [{"note": 1, "fields": {"Id": {"value": "ex-e1"}}}, {"note": 3, "fields": {"Id": {"value": "ex-e3"}}},
             *({"note": n, "fields": {}} for n in (12, 13, 19))]
    assert AC.exos_hors(ctx, infos, {12: "e2", 13: "e3"}) == ([3, 13], [19])
    v = V.voulus([], {"exos_hors": [3, 13]}, "2027-01-01")
    assert len(v) == 4 * len(V.MATIERES) and all(r.endswith(" -nid:3,13") for rs in v.values() for r in rs)


def test_anciens_paquets_verts_seulement():
    assert all(V.ANCIENS.fullmatch(n) for n in ("23-12 - vertes proba", "23-12 - exos verts"))
    assert not any(V.ANCIENS.fullmatch(n) for n in ("23-12 - 2 cours", "23-12 - 3 en apprentissage", "23-12 - exos bleus"))


def test_carte_de_plusieurs_notions_au_programme_des_qu_une_y_est():
    """27/12/2026 : la formule de transfert (ch. 2 et ch. 4 de proba) était rangée « Après les examens »."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import anki_connect as AC
    ch = "Chapitre 2 - V"
    notions = {"p-1": {"matiere": "proba", "chapitre": ch, "sous_chapitre": "2.1 A"},
               "p-2": {"matiere": "proba", "chapitre": "Chapitre 4 - W", "sous_chapitre": "4.1 B"}}
    dispo = {"examens_par_matiere": dict.fromkeys(("topologie", "modelisation", "mesure", "proba"), "2027-01-13")}
    ctx = {"notions": notions, "avancement": {"proba": f"{ch} > 2.1 A"}, "cartes": [], "dispo": dispo,
           "couverture": {"p-1": {"notes": [10, 11]}, "p-2": {"notes": [11, 12]}}}
    infos = [{"note": n, "fields": {}, "chapitre": f"Probabilités 5::{ch}"} for n in (10, 11, 12, 13)]
    assert AC.programme_anki(ctx, infos)["hors"] == {f"Probabilités 5::{ch}": [12]}
