"""Corrigés rédigés par Claude : `matieres/<matiere>/corriges.md` → `corriges.pdf` à côté, puis `corrige` des exercices
(`statut: verifie`, fichier et page) mis à jour dans `exercices*.yaml`. À relancer après toute correction du .md.

    python tools/corriges.py topologie

Une section par exercice : `## <id>`. L'énoncé est repris d'`exercices.yaml`. Il faut Edge et Anki (son MathJax) sur ce PC."""
import html
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import pymupdf
import yaml

RACINE = Path(__file__).resolve().parent.parent
MATHJAX = "_aqt/data/web/js/vendor/mathjax/tex-chtml-full.js"
MENTION = "Pas de corrigé officiel : solution vérifiée par Claude, à confirmer."
CSS = """@page{size:A4;margin:16mm 17mm} body{font:11pt/1.45 Cambria,Georgia,serif;color:#111}
h1{font-size:19pt;margin:0 0 6pt} h2{font-size:13.5pt;margin:0 0 5pt;border-bottom:1.5px solid #234;padding-bottom:3pt}
section{break-before:page} h2{break-after:avoid} .nb{white-space:nowrap} .enonce{background:#f1f4f8;padding:6pt 10pt;margin:6pt 0 9pt}
.src{font-size:9pt;color:#555;margin:0 0 4pt} p{margin:5pt 0} ul,ol{margin:4pt 0;padding-left:18pt} li{margin:3pt 0}
table{border-collapse:collapse;margin:6pt 0} td,th{border:1px solid #999;padding:2pt 9pt;text-align:center}
mjx-container[display=true]{margin:.55em 0!important}"""


def sections(texte: str) -> tuple[str, dict]:
    tete, *reste = re.split(r"^## ", texte, flags=re.M)
    res = {}
    for r in reste:
        i, _, corps = r.partition("\n")
        assert i.strip() not in res, f"exercice en double : {i}"
        res[i.strip()] = corps.strip()
    return tete, res


def en_html(texte: str) -> str:
    """Petit Markdown : paragraphes, listes à puces, tableaux, gras ; les formules ($…$, $$…$$) restent intactes."""
    formules = []

    def garder(m):
        f = html.escape(m[0], quote=False)
        formules.append(f if f.startswith("$$") else f"<span class=nb>{f}</span>")      # ponctuation collée à la formule
        return f"\x00{len(formules) - 1}\x00"
    t = html.escape(re.sub(r"\$\$.+?\$\$|\$[^$]+?\$[.,)]*", garder, texte.strip(), flags=re.S), quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t, flags=re.S)
    res = []
    for bloc in re.split(r"\n\s*\n", t):
        lignes = bloc.split("\n")
        if lignes[0].startswith("|"):
            rangs = [[c.strip() for c in x.strip().strip("|").split("|")] for x in lignes if not re.fullmatch(r"[|\-\s]+", x)]
            res.append("<table>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rangs) + "</table>")
        elif lignes[0].startswith("- "):
            points = re.split(r"\n- ", bloc[2:])
            res.append("<ul>" + "".join(f"<li>{p}</li>" for p in points) + "</ul>")
        else:
            res.append("<p>" + re.sub(r"\n(?=\d+[.)] |\(i+\) |\d+\) )", "<br>", bloc) + "</p>")
    t = re.sub("\x00(\\d+)\x00", lambda m: formules[int(m[1])], "\n".join(res))
    return t.replace("$$<br>", "$$\n")


def trouver(nom: str, chemins) -> Path:
    for c in chemins:
        if c.exists():
            return c
    sys.exit(f"{nom} introuvable sur ce PC : {', '.join(map(str, chemins))}")


def page_html(tete: str, corr: dict, exos: dict, mathjax: Path) -> str:
    titre, _, intro = tete.strip().partition("\n")
    corps = [f"<h1>{en_html(titre.lstrip('# '))[3:-4]}</h1>", en_html(intro)]
    for i, c in corr.items():
        e = exos[i]
        s = e["sources"][0]
        corps.append(f"<section><h2>{html.escape(i)} : {html.escape(e['titre'])}</h2>"
                     f"<p class=src>{html.escape(str(s.get('fichier')))}, {html.escape(str(s.get('numero')))}. {MENTION}</p>"
                     f"<div class=enonce>{en_html(e['enonce'])}</div>{en_html(c)}</section>")
    return ("<!doctype html><html lang=fr><meta charset=utf-8><style>" + CSS + "</style><script>"
            "MathJax={tex:{inlineMath:[['$','$']],displayMath:[['$$','$$']]},options:{enableMenu:false}}</script>"
            f"<script src='{mathjax.as_uri()}'></script><body>" + "\n".join(corps) + "</body></html>")


def relier(chemin: Path, pages: dict, fichier: str) -> list[str]:
    """Écrit `corrige: verifie` sans toucher au reste du fichier ; jamais à la place d'un corrigé officiel."""
    brut = chemin.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in brut else "\n"
    blocs, faits = re.split(r"(?m)^(?=- id: )", brut.replace("\r\n", "\n")), []
    for k, b in enumerate(blocs):
        m = re.match(r"- id: (\S+)", b)
        if not m or m[1] not in pages:
            continue
        neuf, n = re.subn(r"(?m)^  corrige:\n    statut: (?:absent|verifie)\n    ref:(?: null)?\n(?:      .*\n)*",
                          f"  corrige:\n    statut: verifie\n    ref:\n      fichier: {fichier}\n      page: {pages[m[1]]}\n", b)
        if n != 1:
            sys.exit(f"{m[1]} : bloc `corrige` officiel ou inattendu, rien n'est écrit dans {chemin.name}")
        blocs[k] = neuf
        faits.append(m[1])
    if faits:
        chemin.write_bytes("".join(blocs).replace("\n", nl).encode("utf-8"))
    return faits


def main(matiere: str) -> None:
    dossier = RACINE / "matieres" / matiere
    tete, corr = sections((dossier / "corriges.md").read_text(encoding="utf-8"))
    yamls = sorted(dossier.glob("exercices*.yaml"))
    exos = {e["id"]: e for f in yamls for e in yaml.safe_load(f.read_text(encoding="utf-8")) or []}
    inconnus = [i for i in corr if i not in exos or not exos[i].get("enonce")]
    if inconnus:
        sys.exit(f"exercices inconnus ou sans énoncé : {inconnus}")
    local = Path(os.environ.get("LOCALAPPDATA", ""))
    mathjax = trouver("MathJax d'Anki", [local / "Programs/Anki/app_packages" / MATHJAX, local / "Programs/Anki/lib" / MATHJAX])
    edge = trouver("Edge", [Path(os.environ.get(v, "")) / "Microsoft/Edge/Application/msedge.exe"
                            for v in ("ProgramFiles(x86)", "ProgramFiles")])
    pdf = dossier / "corriges.pdf"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        page, sortie = Path(tmp) / "c.html", Path(tmp) / "c.pdf"
        page.write_text(page_html(tete, corr, exos, mathjax), encoding="utf-8")
        subprocess.run([str(edge), "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/profil", "--no-first-run",
                        "--allow-file-access-from-files", "--no-pdf-header-footer", "--virtual-time-budget=60000",
                        f"--print-to-pdf={sortie}", page.as_uri()], check=True, timeout=180, capture_output=True)
        with pymupdf.open(sortie) as doc:
            textes = [p.get_text() for p in doc]
            pages = {i: next((n for n, t in enumerate(textes, 1) if re.search(rf"(?m)^{re.escape(i)} :", t)), None) for i in corr}
            if None in pages.values() or any("$" in t for t in textes):
                sys.exit(f"PDF incomplet (formule non rendue ou titre introuvable) : {[i for i, p in pages.items() if not p]}")
            doc.set_toc([[1, f"{i} : {exos[i]['titre']}", p] for i, p in pages.items()])
            doc.save(pdf, garbage=3, deflate=True)
            nb = len(doc)
    faits = [i for f in yamls for i in relier(f, pages, pdf.relative_to(RACINE).as_posix())]
    print(f"{pdf.relative_to(RACINE)} : {nb} pages, {len(corr)} corrigés, {len(faits)} exercices reliés")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
