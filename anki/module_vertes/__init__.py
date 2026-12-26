"""Module Anki de prof-maths : refait « Vertes du jour » une fois par jour, tout seul (voir vertes.py).

Installé par `python tools/anki_connect.py installer-module`, Anki à relancer ensuite. À la main : Outils → Refaire
les paquets verts du jour. Il attend la synchro d'ouverture et ne fait rien pendant une révision.
"""
import time

from aqt import gui_hooks, mw
from aqt.qt import QAction, QTimer, qconnect
from aqt.utils import showWarning, tooltip

from . import vertes

ATTENTE = 90        # secondes laissées à la synchro d'ouverture avant de construire sans elle
_etat = {"ouvert": 0.0, "synchro": False, "en_synchro": False, "echec": None}


def refaire():
    try:
        faits = vertes.construire(mw.col)
    except Exception as ex:
        _etat["echec"] = mw.col.sched.today      # pas de nouvel essai en boucle ; le menu reste possible
        showWarning(f"Prof-maths : paquets verts non refaits.\n{ex}")
        return
    mw.reset()
    tooltip(f"Vertes du jour : {sum(faits.values())} cartes, {len(faits)} paquets", period=4000)


def verifier():
    if not mw.col or mw.state != "deckBrowser" or _etat["en_synchro"] or mw.progress.busy():
        return
    if not _etat["synchro"] and time.time() - _etat["ouvert"] < ATTENTE:
        return
    if _etat["echec"] != mw.col.sched.today and vertes.a_faire(mw.col):
        refaire()


def _ouverture():
    _etat.update(ouvert=time.time(), synchro=False, en_synchro=False, echec=None)


def _synchro(debut):
    _etat["en_synchro"] = debut
    if not debut:
        _etat["synchro"] = True


gui_hooks.profile_did_open.append(_ouverture)
gui_hooks.sync_will_start.append(lambda: _synchro(True))
gui_hooks.sync_did_finish.append(lambda: _synchro(False))
_minuterie = QTimer(mw)
qconnect(_minuterie.timeout, verifier)
_minuterie.start(20_000)
_action = QAction("Refaire les paquets verts du jour", mw)
qconnect(_action.triggered, lambda *_: refaire())
mw.form.menuTools.addAction(_action)
