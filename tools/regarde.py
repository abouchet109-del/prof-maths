"""Capture « regarde » : une image de la caméra du téléphone (Iriun, DroidCam…) vue comme webcam.

    python tools/regarde.py              capture, l'enregistre (D:\\Temp\\regarde, sinon dossier temporaire), affiche le chemin
    python tools/regarde.py --lister     liste les caméras (indice, nom)
    python tools/regarde.py --camera N   choisit la caméra N et la mémorise (.regarde.json, propre à ce PC)

Une seule image par appel, jamais de flux continu. Les images de plus de 7 jours sont supprimées.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import tempfile
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CONFIG = RACINE / ".regarde.json"
# D: n'existe que sur le PC principal ; ailleurs, le dossier temporaire de Windows (22/12/2026)
DOSSIER = (Path("D:/Temp") if Path("D:/").exists() else Path(tempfile.gettempdir())) / "regarde"
JOURS_GARDES = 7
WEBCAM_INTEGREE = "hd webcam"
IMAGES_CHAUFFE = 15
INDICES_SONDES = range(6)  # repli sans noms : on essaie les indices 0 à 5


# --- Logique pure (testée sans caméra) ---

def est_integree(nom: str | None) -> bool:
    return bool(nom) and WEBCAM_INTEGREE in nom.lower()


def choisir_indice(cameras: list[tuple[int, str | None]], memorise: int | None = None) -> int | None:
    """Caméra mémorisée si elle existe encore, sinon la première qui n'est pas la webcam intégrée."""
    indices = [i for i, _ in cameras]
    if memorise is not None and memorise in indices:
        return memorise
    for i, nom in cameras:
        if not est_integree(nom):
            return i
    return None


def nom_fichier(maintenant: dt.datetime) -> str:
    return maintenant.strftime("%Y%m%d-%H%M%S") + ".jpg"


def nettoyer(dossier: Path, maintenant: float | None = None, jours: int = JOURS_GARDES) -> list[Path]:
    """Supprime les .jpg de plus de `jours` jours (date de modification) ; renvoie ce qui a été supprimé."""
    if not dossier.is_dir():
        return []
    limite = (time.time() if maintenant is None else maintenant) - jours * 86400
    supprimes = []
    for f in dossier.glob("*.jpg"):
        if f.is_file() and f.stat().st_mtime < limite:
            f.unlink()
            supprimes.append(f)
    return supprimes


def lire_config(chemin: Path = CONFIG) -> int | None:
    try:
        v = json.loads(chemin.read_text(encoding="utf-8")).get("camera")
    except (OSError, ValueError, AttributeError):
        return None
    return v if isinstance(v, int) else None


def ecrire_config(indice: int, chemin: Path = CONFIG) -> None:
    chemin.write_text(json.dumps({"camera": indice}) + "\n", encoding="utf-8")


# --- Caméras (nécessite OpenCV) ---

def lister_cameras() -> list[tuple[int, str | None]]:
    import cv2

    try:
        from cv2_enumerate_cameras import enumerate_cameras
        return sorted((c.index, c.name) for c in enumerate_cameras(cv2.CAP_DSHOW))
    except ImportError:
        pass
    trouvees = []
    for i in INDICES_SONDES:
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        if cap.isOpened():
            trouvees.append((i, None))
        cap.release()
    return trouvees


def capturer(indice: int):
    """Renvoie (image, largeur, hauteur) ou lève RuntimeError."""
    import cv2

    cap = cv2.VideoCapture(indice, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap.release()
        raise RuntimeError(f"la caméra {indice} ne s'ouvre pas")
    try:
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
        image = None
        for _ in range(IMAGES_CHAUFFE):  # autofocus et exposition se stabilisent
            ok, frame = cap.read()
            if ok and frame is not None:
                image = frame
            time.sleep(0.05)
        if image is None:
            raise RuntimeError(f"la caméra {indice} ne renvoie aucune image")
        h, w = image.shape[:2]
        return image, w, h
    finally:
        cap.release()


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Capture une image de la caméra du téléphone.")
    p.add_argument("--lister", action="store_true", help="liste les caméras disponibles")
    p.add_argument("--camera", type=int, metavar="N", help="choisit la caméra N et la mémorise")
    p.add_argument("--dossier", type=Path, default=DOSSIER, help=argparse.SUPPRESS)
    a = p.parse_args(argv)

    try:
        import cv2
    except ImportError:
        print("OpenCV manque : .venv/Scripts/python.exe -m pip install opencv-python cv2-enumerate-cameras",
              file=sys.stderr)
        return 2

    cameras = lister_cameras()
    memorise = lire_config()

    if a.lister:
        if not cameras:
            print("Aucune caméra trouvée.")
            return 1
        choix = choisir_indice(cameras, memorise)
        for i, nom in cameras:
            marques = []
            if i == choix:
                marques.append("utilisée par défaut")
            if est_integree(nom):
                marques.append("webcam intégrée : elle te filme, pas la feuille")
            print(f"{i} : {nom or 'nom inconnu'}" + (f"  ({', '.join(marques)})" if marques else ""))
        if choix is None:
            print("Aucune caméra de téléphone : lance Iriun sur le téléphone et sur le PC, puis relance --lister.")
        return 0

    if a.camera is not None:
        if a.camera not in [i for i, _ in cameras]:
            print(f"La caméra {a.camera} n'existe pas. Lance : python tools/regarde.py --lister", file=sys.stderr)
            return 1
        indice = a.camera
        ecrire_config(indice)
        print(f"Caméra {indice} mémorisée.")
    else:
        indice = choisir_indice(cameras, memorise)
        if indice is None:
            print("Aucune caméra de téléphone trouvée (seule la webcam intégrée est visible). "
                  "Lance Iriun Webcam sur le téléphone et sur le PC, puis réessaie.", file=sys.stderr)
            return 1

    try:
        image, w, h = capturer(indice)
    except RuntimeError as e:
        print(f"Capture impossible : {e}. Vérifie qu'Iriun tourne sur le téléphone et sur le PC.", file=sys.stderr)
        return 1
    if image.mean() < 5:
        print(f"Image noire (caméra {indice}) : le téléphone n'envoie pas d'image. "
              "Lance Iriun sur le téléphone et sur le PC.", file=sys.stderr)
        return 1

    a.dossier.mkdir(parents=True, exist_ok=True)
    chemin = a.dossier / nom_fichier(dt.datetime.now())
    if not cv2.imwrite(str(chemin), image, [cv2.IMWRITE_JPEG_QUALITY, 92]):
        print(f"Impossible d'écrire {chemin}", file=sys.stderr)
        return 1
    nettoyer(a.dossier)
    print(chemin)
    print(f"({w}x{h}, caméra {indice})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
