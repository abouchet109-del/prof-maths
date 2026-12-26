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
    assert sum(n.startswith(V.EXERCICES) for n in v) == 3 * len(V.MATIERES)      # verts, en apprentissage, bleus
    assert sum(n.startswith(V.ROUGES) for n in v) == len(V.MATIERES)
    assert all(V.BASE in r and "-is:suspended" in r for r in v.values())     # L3 seulement
    assert "-(tag:exercice" in v["Vertes du jour::Topologie::Chapitre 1 - Espace métrique"]


def test_anciens_paquets_verts_seulement():
    assert all(V.ANCIENS.fullmatch(n) for n in ("23-12 - vertes proba", "23-12 - exos verts"))
    assert not any(V.ANCIENS.fullmatch(n) for n in ("23-12 - 2 cours", "23-12 - 3 en apprentissage", "23-12 - exos bleus"))
