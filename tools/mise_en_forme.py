"""Présentation des corrections d'exercices dans Anki, à la manière des corrigés des profs (demande du 01/01/2027).

`correction(verso)` transforme le verso d'une carte d'exercice (format : docs/FORMATS.md, « Cartes d'exercices ») en
HTML à styles en ligne : aligné à gauche quel que soit le type de note, lisible sur téléphone et en mode nuit (les
fonds sont translucides, les références discrètes par opacité). Appelée par `tools/anki.py` à l'export, pour les
cartes d'exercices seulement ; le texte de `cartes.yaml` n'est jamais modifié.

Les 16 anciennes cartes (type « Basique », jamais modifié) : `python -I tools/mise_en_forme.py anciennes` écrit en JSON
{id de la note: HTML de la correction}, à partir d'`anki/anciennes_corrections.yaml`. N'écrit rien dans Anki."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[1]
BLEU, AMBRE, VIOLET = "#2f86d6", "#d07a00", "#9a6ad6"
FORMULE = re.compile(r"\\\[.*?\\\]|\\\(.*?\\\)", re.S)
JETON = re.compile("\x01(\\d+)\x02")
ENTETE = re.compile(r"<b>([^<]*)</b>\s*")
ENCADRES = [(re.compile(r"Idée clé"), BLEU, "47,134,214"), (re.compile(r"Piège"), AMBRE, "208,122,0"),
            (re.compile(r"Coquilles"), VIOLET, "154,106,214")]
SECTION = re.compile(r"Idée clé|Arguments|Vital|Correction|Autre|Piège|Coquilles|Bilan|Énoncé|En plus|Rappel")
TITRE = re.compile(r"<i>([^<]*)</i>\s*|<b>([^<]*[.:]|(?:Question|Q)\s?\d[^<]*)</b>\s*|<b>([^<]*)</b>$")
# Étiquette d'une étape : « 1. », « 2a. », « 3.1 », « a) », « (ii) », « (⇒) », un tiret ou une puce.
NUMERO = r"(?:\d{1,2}(?:\.\d{1,2})?[a-z]?\d?'?[.)]|[a-f]\d?'?[.)]|\((?:[ivx]{1,4}|[a-f]|\d{1,2}|[⇒⇐⊂⊃≤≥])\))"
ETIQUETTE = re.compile(rf"({NUMERO}|[–•—])\s+(?=\S)")
REFERENCE = re.compile(r"(?:cf\. |voir |par |d'après )?(?:la |le |les |l')?(?:Déf|Prop|Thm|Th\.|Cor\.|Lemme|Rem|Exemple|Critère|"
                       r"TD ?\d|[Qq]uestions? \d|[éÉ]tapes? \d|ajout|hypothèse|énoncé|poly)")
NUMERO_COURS = re.compile(r"\b(?:Déf|Prop|Thm|Cor|Rem|Lemme|Exemple|Critère)s?\.? ?\d")
# Une formule ne se sépare jamais de la ponctuation qui la touche (« (K fermé », « = 0 ; »).
COLLE = re.compile("[(«\xa0]*\x01\\d+\x02(?:[),.…]|\xa0[;:!?»])+|[(«]\xa0?\x01\\d+\x02")


# Intervalles à la française : sans \\mathopen et \\mathclose, MathJax colle « =]0,1[ » et écrit « ] - ∞ ».
CROCHET = r"(?<!\\left)(?<!\\right)(?<!\\[bB]ig)(?<!\\[bB]ig[glr])(?<!\\[bB]igg[lr])(?<!pt)(?<!em)(?<!\\)"
BORNES = r"(?:\s|\\,)*(?!,|\\c[ua]p|\\subset|\\times|\\setminus|\\quad|\\in(?![a-z])|[=)}\s\\]?,)[^][=&]*?(?<!\\),[^][=&]*?" + CROCHET
OUVERT = re.compile(CROCHET + r"\](?=" + BORNES + r"[][])")
FERME = re.compile(r"(?:(?<=\\mathopen\])|(?<![a-zA-Z\\])(?<=\[)|(?<=\\in\[)|(?<=\\cup\[)|(?<=\\cap\[)|(?<=\\times\[)|(?<=\\subset\[))"
                   r"(" + BORNES + r")\[(?!\d+(?:pt|em))")


def _formule(formule: str) -> str:
    dedans = OUVERT.sub(r"\\mathopen]", formule[2:-2])
    dedans = FERME.sub(r"\1\\mathclose[", dedans)
    if dedans.count(r"\begin{") == 1 and re.search(r"\\begin\{(?:aligned|cases)\}.*\\(?:[dt]?frac|int|sum|prod|big)", dedans, re.S):
        dedans = re.sub(r"\\\\(?!\[)", r"\\\\[.4em]", dedans)  # fractions et intégrales : lignes plus espacées
    return formule[:2] + dedans + formule[-2:]


def _balance(s: str) -> bool:
    return all(s.count(f"<{b}>") == s.count(f"</{b}>") for b in ("b", "i", "u", "em", "strong", "code"))


def _parentheses(s: str):
    """Groupes (début, fin) de parenthèses de premier niveau ; les formules sont déjà remplacées par des jetons."""
    pile, groupes = 0, []
    for k, c in enumerate(s):
        if c == "(":
            if not pile:
                debut = k
            pile += 1
        elif c == ")" and pile:
            pile -= 1
            if not pile:
                groupes.append((debut, k + 1))
    return groupes


def _discret(s: str) -> str:
    """Références au cours et mentions « (ajout) » en plus petit et plus pâle."""
    sortie, fin = [], 0
    for a, b in _parentheses(s):
        dedans = s[a + 1:b - 1]
        if _balance(dedans) and (b - a <= 170 and REFERENCE.match(dedans) or b - a <= 90 and NUMERO_COURS.search(dedans)):
            sortie += [s[fin:a], f'<span style="opacity:.62;font-size:.86em">{s[a:b]}</span>']
            fin = b
    return "".join(sortie) + s[fin:]


def _majuscule(s: str) -> str:
    return s if s[:1] in "αβγδελμνπστφω" else s[:1].upper() + s[1:]


def _morceaux(s: str) -> list[str]:
    """Coupe un paragraphe de conseils aux « ; » et aux fins de phrase hors parenthèses et guillemets."""
    bouts, debut, pile = [], 0, 0
    for k, c in enumerate(s):
        pile += (c in "(«") - (c in ")»")
        suite = s[k + 1:]
        fin_phrase = c == "." and re.match(r" (?:<[bi]>)?[A-ZÉÀÇ\x01«]", suite) and not re.search(
            r"(?:\b(?:Déf|Prop|Thm|Cor|Rem|Ex|cf|p|ex|resp|c-à-d|[A-Z]))$", s[:k])
        if pile <= 0 and ((c == ";" and suite.startswith(" ")) or fin_phrase) and _balance(s[debut:k]):
            bouts.append(s[debut:k].strip().rstrip(".") + ".")
            debut = k + 1
    return [b for b in [*bouts, s[debut:].strip()] if b]


def correction(verso: str, centre: bool = False) -> str:
    """HTML de la correction. `centre` : la note centre son texte (type « Basique »), le bloc reste au milieu."""
    formules: list[str] = []

    def ranger(m):
        formules.append(m[0])
        return f"\x01{len(formules) - 1}\x02"

    def bloc(k: str) -> bool:
        return formules[int(k)].startswith("\\[")

    def coller(s: str) -> str:
        return COLLE.sub(lambda m: m[0] if any(bloc(k) for k in JETON.findall(m[0]))
                         else f'<span style="white-space:nowrap">{m[0]}</span>', s)

    def texte(s: str, marge: str = ".5em 0") -> str:
        """Un paragraphe ; une formule en bloc devient sa propre ligne, centrée, qui défile si elle est trop large."""
        sortie, courant = [], ""
        for bout in re.split("(\x01\\d+\x02)", s):
            m = JETON.fullmatch(bout)
            if m and bloc(m[1]):
                sortie += [courant, m[0]]
                courant = ""
            else:
                courant += bout
        sortie.append(courant)
        html = []
        for k, p in enumerate(sortie):
            if k % 2:
                html.append('<div style="margin:-.35em 0 -.7em;overflow-x:auto;overflow-y:hidden;text-align:center;'
                            f'font-size:clamp(13px,3.6vw,1em)">{p}</div>')
            elif p.strip():
                html.append(f'<div style="margin:{marge}">{coller(_discret(p.strip()))}</div>')
        return "".join(html)

    def etape(label: str, contenu: list[str], fort: bool = False) -> str:
        puce = label in "–•—"
        style = "opacity:.6" if puce else f"font-weight:bold;color:{BLEU}" if fort else "font-weight:bold;opacity:.75"
        return (f'<div style="display:flex;margin:{"1em" if fort else ".3em" if puce else ".65em"} 0 .3em">'
                f'<div style="flex:0 0 auto;min-width:{"1em" if puce else "2.1em"};padding-right:.35em;{style}">{label}</div>'
                f'<div style="flex:1 1 0;min-width:0">{"".join(contenu)}</div></div>')

    brut = FORMULE.sub(ranger, verso.replace("\r\n", "\n"))
    brut = re.sub(r" (?=[;:!?»])", "\xa0", brut).replace("« ", "«\xa0")
    lignes = [l.strip() for l in re.split(r"<br\s*/?>\n?|\n", brut)]
    sections: list[tuple[str, list[str]]] = [("", [])]
    for l in lignes:
        m = ENTETE.match(l)
        if m and SECTION.match(m[1]):
            sections.append((m[1], [l[m.end():]]))
        elif sections[-1][0].startswith("Idée") and TITRE.match(l):  # carte sans ligne « Correction : »
            sections.append(("Correction", ["", l]))
        else:
            sections[-1][1].append(l)

    def corps(ls: list[str], conseils: bool = False) -> str:
        sortie: list[str] = []
        ouverte = None  # étape en cours : (étiquette, contenu, forte)
        puces = None    # tirets à l'intérieur de l'étape en cours

        def fermer():
            nonlocal ouverte, puces
            if puces:
                (ouverte[1] if ouverte else sortie).append(etape(*puces))
                puces = None
            if ouverte:
                sortie.append(etape(*ouverte))
                ouverte = None

        for l in ls:
            if not l:
                fermer()
                continue
            t = TITRE.match(l)
            titre = (t[1] or t[2] or t[3] or "").strip() if t else ""
            if t and not conseils and not (t[1] and titre.startswith("(")):
                fermer()
                titre = titre.rstrip(" \xa0:")
                reste = l[t.end():]
                if re.fullmatch(NUMERO, titre) and reste:
                    ouverte = (titre, [texte(reste, "0")], True)
                else:
                    if re.fullmatch(r"\d+\.?", titre):
                        titre = f"Question {titre.rstrip('.')}"
                    if re.fullmatch(r"\([^()]*(?:\([^()]*\))?[^()]*\)[.:\xa0]*", reste):  # « (Déf. 1.1). » après un titre
                        titre += f' <span style="font-weight:normal;opacity:.62;font-size:.86em">{reste}</span>'
                        reste = ""
                    sortie.append(f'<div style="font-weight:bold;color:{BLEU};margin:1.3em 0 .4em">{coller(titre)}</div>')
                    if reste:
                        sortie.append(texte(reste))
                continue
            e = ETIQUETTE.match(l)
            if e and e[1] in "–•—":
                if puces:
                    (ouverte[1] if ouverte else sortie).append(etape(*puces))
                puces = (e[1], [texte(l[e.end():], "0")])
            elif e:
                fermer()
                ouverte = (e[1], [texte(l[e.end():], "0")], False)
            elif puces and (not ouverte or JETON.fullmatch(l)):
                puces[1].append(texte(l))
            elif puces:
                ouverte[1].append(etape(*puces))
                puces = None
                ouverte[1].append(texte(l))
            elif ouverte:
                ouverte[1].append(texte(l))
            else:
                sortie.append(texte(l))
        fermer()
        return "".join(sortie)

    html = []
    for titre, ls in sections:
        if not any(ls):
            continue
        nom = titre.rstrip(" \xa0:.")
        encadre = next(((c, f) for r, c, f in ENCADRES if r.match(nom)), None)
        if encadre:
            couleur, fond = encadre
            if not nom.startswith("Idée"):
                avant = len(ls)
                ls = [x for l in ls for x in (_morceaux(l) if len(JETON.sub("xxxxxxxx", l)) > 130 and not ETIQUETTE.match(l)
                                              else [l])]
                coupe = len(ls) > avant
                if sum(map(bool, ls)) > 1 and (coupe and not any(l[:1] in "–•—" for l in ls if l)
                                               or not any(ETIQUETTE.match(l) for l in ls)):
                    ls = [f"• {l}" if l else l for l in ls]
            html.append(f'<div style="border-left:4px solid {couleur};background:rgba({fond},.11);padding:.5em .8em;'
                        f'margin:1.1em 0;border-radius:0 6px 6px 0"><div style="font-weight:bold;color:{couleur}">{nom}</div>'
                        f'{corps([re.sub(r"^((?:[–•—] )?)(.)", lambda m: m[1] + _majuscule(m[2]), l) for l in ls], True)}</div>')
        elif nom:
            ls = [_majuscule(ls[0]), *ls[1:]]
            if re.match("Arguments|Vital", nom) and not any(l[:1] in "–•—" for l in ls if l) and len(points := [p for l in ls for p in _morceaux(l)]) > 1:
                ls = [f"• {_majuscule(p)}" for p in points]
            m = re.fullmatch(r"(Correction) (\(.*\))", nom)  # « (corrigé officiel) » en gras ou non : même rendu
            nom, mention = (m[1], m[2]) if m else (nom, "")
            note = ls[0].rstrip(" \xa0:.") if re.fullmatch(r"(?:<i>)?\([^()]*(?:\([^()]*\)[^()]*)*\)(?:</i>)?[.:\xa0 ]*", ls[0]) else ""
            entete = f"{mention} {note}".strip()
            html.append(f'<div style="font-weight:bold;font-size:1.08em;margin:1.4em 0 .5em;padding-bottom:.15em;'
                        f'border-bottom:1px solid rgba(128,128,128,.45)">{nom}'
                        + (f' <span style="font-weight:normal;opacity:.62;font-size:.8em">{entete}</span>' if entete else "")
                        + f'</div>{corps(ls[1:] if note else ls)}')
        else:
            html.append(corps(ls))
    enveloppe = ("text-align:left;max-width:46em;line-height:1.55;font-size:clamp(15px,4.3vw,1em);overflow-wrap:break-word"
                 + (";margin:0 auto" if centre else ""))
    rendu = f'<div style="{enveloppe}">{"".join(html)}</div>'
    return JETON.sub(lambda m: _formule(formules[int(m[1])]), rendu)


def anciennes() -> dict[str, str]:
    """{id de la note : HTML} des 16 anciennes cartes ; une liste reprend le verso de ces cartes du harness, entre ses titres."""
    textes = yaml.safe_load((RACINE / "anki" / "anciennes_corrections.yaml").read_text(encoding="utf-8"))
    versos = {c["id"]: c["verso"] for f in (RACINE / "matieres").glob("*/cartes.yaml")
              for c in yaml.safe_load(f.read_text(encoding="utf-8")) or []}
    titre = '<div style="text-align:left;max-width:40em;margin:1.4em auto 0;font-weight:bold;font-size:1.15em">%s</div>'
    return {str(nid): "".join(correction(versos[i], centre=True) if i in versos else titre % i for i in t)
            if isinstance(t, list) else correction(t, centre=True) for nid, t in textes.items()}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] != ["anciennes"]:
        raise SystemExit(__doc__)
    print(json.dumps(anciennes(), ensure_ascii=False, indent=1))
