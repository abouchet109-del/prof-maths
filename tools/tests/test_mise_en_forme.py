"""Présentation des corrections d'exercices : rien n'est perdu, l'alignement est dans le champ, le cours ne change pas."""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import anki as A  # noqa: E402
import mise_en_forme as M  # noqa: E402

VERSO = (r"<b>Idée clé :</b> l'espace \(X\).<br>" "\n<br>\n"
         r"<b>Correction :</b> (pas de corrigé officiel : vérifiée par Claude, à confirmer)<br>"
         r"<i>1. Ouvert.</i><br>1a. Soit \(x\in]0,1[\) (Prop. 4). Alors<br>\[f(x)=1\]<br>donc oui.<br>– premier cas ;<br>"
         r"– second cas.<br><br><b>Piège :</b> un ouvert n'est pas une boule (c'est une réunion) ; \(r\gt0\) dépend de \(x\). "
         r"Une boule n'est jamais vide, elle contient son centre.<br><br><b>Coquilles / points d'attention :</b> 3 oublis.")


def lisible(s):
    return re.sub(r"\s|•|[.;]", "", re.sub(r"<[^>]*>", "", s)).lower()


def test_rien_de_perdu():
    rendu = re.sub(r"\\math(?:open|close)", "", M.correction(VERSO))
    attendu = re.sub(r" ?: ?</b>", "</b>", VERSO)
    assert lisible(rendu) == lisible(attendu)


def test_structure():
    h = M.correction(VERSO)
    assert h.startswith('<div style="text-align:left')
    assert h.count("<div") == h.count("</div>") and h.count("<span") == h.count("</span>")
    assert "<br" not in h and ">1a.</div>" in h
    assert h.count("border-left:4px solid") == 3
    assert '(Prop. 4)</span>' in h and "(c'est une réunion)</span>" not in h
    assert r'text-align:center;font-size' in h and r"\[f(x)=1\]</div>" in h
    assert ">3 oublis" in h.replace("\xa0", " ")  # « 3 oublis » n'est pas une étape numérotée 3


@pytest.mark.parametrize("brut, attendu", [
    (r"\(]-\infty,0[\cup]3,+\infty[\)", r"\(\mathopen]-\infty,0\mathclose[\cup\mathopen]3,+\infty\mathclose[\)"),
    (r"\([0,1]\times[2,3[\)", r"\([0,1]\times[2,3\mathclose[\)"),
    (r"\(\mathbb E[X],\ Y\in[0,1]\)", r"\(\mathbb E[X],\ Y\in[0,1]\)"),
    (r"\(\Big]\frac1{n+1},\frac1n\Big[\)", r"\(\Big]\frac1{n+1},\frac1n\Big[\)"),
    (r"\[\begin{aligned}a&=\frac12\\&=b\end{aligned}\]", r"\[\begin{aligned}a&=\frac12\\[.4em]&=b\end{aligned}\]"),
])
def test_formule(brut, attendu):
    assert M._formule(brut) == attendu


def test_cartes_de_cours_inchangees():
    for c in A.charger():
        if "exercice" in (c.get("tags") or []):
            h = A.html(A.verso(c))
            assert h.count("&lt;") == A.html(c["verso"]).count("&lt;"), c["id"]  # aucune balise du rendu prise pour un « < »
            assert h.count("<div") == h.count("</div>"), c["id"]
            assert len(re.findall(r"\\\(|(?<!\\)\\\[", h)) == len(re.findall(r"\\\(|(?<!\\)\\\[", c["verso"])), c["id"]
        else:
            assert A.verso(c) is c["verso"]


def test_listes():
    h = M.correction("<b>Idée clé :</b> x<br><b>Arguments à écrire absolument :</b><br>• un ; deux<br>• trois<br>"
                     "<b>Correction (corrigé officiel) :</b><br>1. oui")
    assert h.count(">•</div>") == 2  # puces déjà écrites : ni doublées ni recoupées
    assert ">(corrigé officiel)</span>" in h and "Correction <span" in h


def test_anciennes_liste_garde_ses_titres():
    html = M.anciennes()["1786488698389"]
    assert html.index(r"Question 1 (\(F\)") < html.index("Idée clé") < html.index(r"Question 2 (\(P\)") < html.rindex("Idée clé")
