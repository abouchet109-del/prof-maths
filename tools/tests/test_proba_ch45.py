"""16/12/2026 : proba ch. 4-5 dans le périmètre (ils tombent au contrôle final de mesure) ; l'examen de proba, donc
son blanc, reste limité aux ch. 1 à 3 (`dispo.limite_examen_blanc`)."""
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import plan as P  # noqa: E402
import test_regles as T  # noqa: E402

CH3 = "Chapitre 3 - L > 3.5.5 M"


def an(id, sc, t):
    return dict(T.annale(id, "2025-26", "proba", t), sous_chapitre=sc)


def test_limite_examen_blanc_borne_le_blanc_pas_le_perimetre():
    exos = [an("p-ch3", "Chapitre 3 - L > 3.1 A", 30), an("p-ch4", "Chapitre 4 - V > 4.3.3 G", 40),
            T.ex("v-ch5", "proba", sc="Chapitre 5 - C > 5.1 BC", imp="vital", t=20)]
    dispo = {"annales_a_la_fin": True, "examens_blancs_dates": True,
             "limite_examen_blanc": {"proba": CH3}}
    c = T.ctx(exos, [], dispo=dispo, avancement={"proba": "Chapitre 5 - C > 5.3.3 TCL"})
    assert all(P.dans_perimetre(c, e) for e in c["exercices"])           # ch. 4-5 travaillés
    assert [e["id"] for e in P.examens_blancs(c, c["exercices"], True)["proba"]] == ["p-ch3"]
    sans = T.ctx(exos, [], dispo={k: v for k, v in dispo.items() if k != "limite_examen_blanc"},
                 avancement={"proba": "Chapitre 5 - C > 5.3.3 TCL"})
    assert [e["id"] for e in P.examens_blancs(sans, sans["exercices"], True)["proba"]] == ["p-ch3", "p-ch4"]
