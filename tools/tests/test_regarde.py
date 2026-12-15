"""Tests de la logique de tools/regarde.py qui ne demande pas de caméra."""
import datetime as dt
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import regarde as R  # noqa: E402

WEBCAM = (0, "HD WebCam")
IRIUN = (1, "Iriun Webcam")


def test_defaut_ignore_la_webcam_integree():
    assert R.choisir_indice([WEBCAM, IRIUN]) == 1
    assert R.choisir_indice([IRIUN, WEBCAM]) == 1


def test_seule_la_webcam_integree_donne_none():
    assert R.choisir_indice([WEBCAM]) is None
    assert R.choisir_indice([]) is None


def test_camera_memorisee_prioritaire_si_elle_existe():
    assert R.choisir_indice([WEBCAM, IRIUN, (2, "DroidCam")], memorise=2) == 2
    assert R.choisir_indice([WEBCAM, IRIUN], memorise=5) == 1  # disparue : repli


def test_nom_inconnu_compte_comme_telephone():
    assert R.choisir_indice([(0, None), (1, None)]) == 0


def test_nom_integree_insensible_a_la_casse():
    assert R.est_integree("hd webcam") and R.est_integree("HD WebCam (USB)")
    assert not R.est_integree("Iriun Webcam") and not R.est_integree(None)


def test_nom_fichier():
    assert R.nom_fichier(dt.datetime(2026, 12, 5, 9, 3, 7)) == "20261205-090307.jpg"


def test_nettoyage_garde_sept_jours(tmp_path):
    maintenant = time.time()
    vieux = tmp_path / "20261201-100000.jpg"
    recent = tmp_path / "20261214-100000.jpg"
    autre = tmp_path / "notes.txt"
    for f, age_j in ((vieux, 8), (recent, 6), (autre, 30)):
        f.write_bytes(b"x")
        t = maintenant - age_j * 86400
        os.utime(f, (t, t))
    assert R.nettoyer(tmp_path, maintenant) == [vieux]
    assert not vieux.exists() and recent.exists() and autre.exists()


def test_nettoyage_dossier_absent(tmp_path):
    assert R.nettoyer(tmp_path / "rien") == []


def test_config_aller_retour_et_robustesse(tmp_path):
    c = tmp_path / "c.json"
    assert R.lire_config(c) is None
    R.ecrire_config(3, c)
    assert R.lire_config(c) == 3
    c.write_text("pas du json", encoding="utf-8")
    assert R.lire_config(c) is None
