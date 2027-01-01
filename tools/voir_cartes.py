"""Voir des cartes d'exercices telles qu'Anki les affichera, avant de les importer (règle du 01/01/2027 : toute carte
nouvelle se regarde rendue). N'écrit rien dans Anki ni dans le dépôt.

    python tools/voir_cartes.py ex-topo-td3-ex10 ex-topo-td1-ex12

Une image par carte (téléphone à gauche, PC à droite), chemin affiché ; signale les formules en erreur, trop larges ou
à faire défiler sur téléphone. Il faut Edge et Anki (son MathJax) sur ce PC."""
import html as H
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anki  # noqa: E402
from corriges import MATHJAX, trouver  # noqa: E402

TELEPHONE, PC = 390, 900
MESURE = """<script>onload=async()=>{await MathJax.startup.promise;const t=document.getElementById('tel'),o=[];
const nom=e=>e.closest('.verso')?'correction':'énoncé',b=t.getBoundingClientRect().right;
for(const e of t.querySelectorAll('[style*="overflow-x"]'))if(e.scrollWidth>e.clientWidth+1)o.push([nom(e),'bloc à faire défiler',e.scrollWidth-e.clientWidth]);
for(const e of t.querySelectorAll('mjx-container')){if(e.closest('[style*="overflow-x"]'))continue;const d=e.getBoundingClientRect().right-b;if(d>-3)o.push([nom(e),'formule trop large',Math.round(d)])}
const r=document.createElement('pre');r.hidden=true;r.textContent='@@'+JSON.stringify({h:document.documentElement.scrollHeight,
n:t.querySelectorAll('mjx-container').length,err:t.querySelectorAll('mjx-merror').length,o})+'@@';document.body.append(r)}</script>"""


def page(carte: dict, mathjax: Path) -> str:
    corps = f"{anki.html(carte['recto'])}<hr id=answer><div class=verso>{anki.html(anki.verso(carte))}</div>"
    cadres = "".join(f"<div class=card {i} style='width:{l}px;padding:10px;box-sizing:border-box;overflow:hidden'>{corps}</div>"
                     for l, i in ((TELEPHONE, "id=tel"), (PC, "")))
    return ("<!doctype html><meta charset=utf-8><style>" + anki.CSS + "body{margin:0;display:flex;gap:20px;align-items:flex-start;"
            "background:#bbb}</style><script>MathJax={tex:{inlineMath:[['\\\\(','\\\\)']],displayMath:[['\\\\[','\\\\]']]}}</script>"
            f"<script src='{mathjax.as_uri()}'></script>{MESURE}<body>{cadres}</body>")


def main(ids: list[str]) -> int:
    cartes = {c["id"]: c for c in anki.charger()}
    if inconnus := [i for i in ids if i not in cartes]:
        sys.exit(f"cartes inconnues : {inconnus}")
    local = Path(os.environ.get("LOCALAPPDATA", ""))
    mathjax = trouver("MathJax d'Anki", [local / "Programs/Anki/app_packages" / MATHJAX, local / "Programs/Anki/lib" / MATHJAX])
    edge = trouver("Edge", [Path(os.environ.get(v, "")) / "Microsoft/Edge/Application/msedge.exe"
                            for v in ("ProgramFiles(x86)", "ProgramFiles")])
    sortie = Path(tempfile.gettempdir()) / "prof-maths-cartes"
    sortie.mkdir(exist_ok=True)
    mauvaises = 0
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        def lancer(f: Path, *options: str) -> str:
            return subprocess.run([str(edge), "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/profil", "--no-first-run",
                                   "--allow-file-access-from-files", "--hide-scrollbars", "--virtual-time-budget=20000", *options,
                                   f.as_uri()], check=True, timeout=90, capture_output=True).stdout.decode("utf-8", "replace")
        for i in ids:
            f, image = Path(tmp) / f"{i}.html", sortie / f"{i}.png"
            f.write_text(page(cartes[i], mathjax), encoding="utf-8")
            larg = TELEPHONE + PC + 20
            m = re.search(r"@@(\{.*?\})@@", lancer(f, f"--window-size={larg},900", "--dump-dom"), re.S)
            if not m:
                sys.exit(f"{i} : la page ne s'est pas rendue")
            r = json.loads(H.unescape(m[1]))
            lancer(f, f"--window-size={larg},{r['h']}", f"--screenshot={image}")
            soucis = [f"{r['err']} formule(s) en erreur"] * bool(r["err"]) + [f"{ou} : {quoi} (+{px} px)" for ou, quoi, px in r["o"]]
            mauvaises += bool(soucis)
            print(f"{i} : {r['n']} formules, {' ; '.join(soucis) or 'rien ne dépasse'}\n  {image}")
    return int(mauvaises > 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
