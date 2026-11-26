# -*- coding: utf-8 -*-
"""Buduje zakladki z pytaniami w wykladach oraz zbiorcza strone pytania.html.

Dane: tools/pytania/w<N>.json
Wyjscie:
  * sekcja #pytania-z-lat w wyklad-<N>.html (+ pozycja w spisie tresci)
  * pytania.html - wszystkie pytania z filtrem po zestawie, wykladzie i rodzaju

Skrypt jest idempotentny: ponowne uruchomienie podmienia sekcje i wpis w spisie tresci.

Uruchomienie:  python tools/build_pytania.py
"""

import json
import os
import re
import hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tools", "pytania")

SEC_ID = "pytania-z-lat"
SEC_TITLE = "\U0001F4DD Pytania z lat poprzednich"
TOC_LABEL = "\U0001F4DD Pytania z lat"

TITLES = {
    1: "Toksykologia ogólna",
    2: "Losy ksenobiotyków w organizmie",
    3: "Metabolizm ksenobiotyków",
    4: "Mechanizmy działania toksycznego",
    5: "Zatrucia roślinami u zwierząt",
    6: "Podstawy toksykometrii",
    7: "Toksykologia środowiska",
}

# etykieta zestawu w polu "src"  ->  nazwa uzywana w filtrze
SET_MAP = {
    "29.11.2024": ["2024/2025"],
    "14.01.2025": ["2024/2025"],
    "2.12.2022": ["2022"],
    "2016": ["2016"],
    "2019": ["2019"],
    "2016 i 2019": ["2016", "2019"],
    "2016/2019": ["2016", "2019"],
    "Egzamin": ["Egzamin"],
}
SET_ORDER = ["2024/2025", "2022", "2019", "2016", "Egzamin"]


def esc_attr(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def sets_of(src):
    out = []
    for tok in [t.strip() for t in src.split("·")]:
        for s in SET_MAP.get(tok, []):
            if s not in out:
                out.append(s)
    return out


def render_q(q, lecture=None):
    """Jedno pytanie jako <details>. lecture != None -> wersja na strone zbiorcza."""
    attrs = ' class="q"'
    if lecture is not None:
        attrs = ' class="q" data-lecture="%d" data-type="%s" data-sets="%s"' % (
            lecture,
            q["type"],
            esc_attr(" ".join(sets_of(q["src"]))),
        )
    out = ["  <details%s>" % attrs]
    out.append(
        '    <summary>%s <span class="tag">%s</span></summary>'
        % (q["q"], esc_attr(q["src"]))
    )
    if q.get("opts"):
        good = set(q.get("good") or [])
        out.append('    <ul class="opt">')
        for letter, text in q["opts"]:
            cls = ' class="good"' if letter in good else ""
            out.append("      <li%s><b>%s)</b> %s</li>" % (cls, letter, text))
        out.append("    </ul>")
    if q.get("ans"):
        out.append('    <p class="ans"><b>Odpowiedź:</b> %s</p>' % q["ans"])
    if q.get("note"):
        out.append('    <p class="note">%s</p>' % q["note"])
    out.append("  </details>")
    return "\n".join(out)


# ---------------------------------------------------------------- zakladka


def build_section(items, n):
    closed = [q for q in items if q["type"] == "z"]
    openq = [q for q in items if q["type"] == "o"]
    intro = (
        "Pytania z zaliczeń 2024/2025, 2022, 2019 i 2016 oraz z działu „Egzamin”, "
        "wybrane do tematu tego wykładu. Odpowiedzi według klucza z opracowania "
        "<em>Toksykologia — pytania z poprzednich lat</em>; znak <b>(?)</b> oznacza pozycję "
        "sporną, opisaną pod pytaniem. "
        '<a href="pytania.html?w=%d">Wszystkie pytania ze wszystkich wykładów →</a>' % n
    )
    parts = ['<section class="quiz exam" id="%s">' % SEC_ID]
    parts.append("  <h2>%s</h2>" % SEC_TITLE)
    parts.append('  <p class="intro">%s</p>' % intro)
    if closed:
        parts.append(
            '  <h3>Pytania zamknięte <span class="count">%d</span></h3>' % len(closed)
        )
        parts.extend(render_q(q) for q in closed)
    if openq:
        parts.append(
            '  <h3>Pytania otwarte i krótkiej odpowiedzi <span class="count">%d</span></h3>'
            % len(openq)
        )
        parts.extend(render_q(q) for q in openq)
    parts.append("</section>")
    return "\n".join(parts)


def inject(html, section):
    if 'id="%s"' % SEC_ID in html:
        html = re.sub(
            r'<section class="quiz exam" id="%s">.*?</section>' % SEC_ID,
            lambda m: section,
            html,
            flags=re.S,
        )
    else:
        marker = '<nav class="pager">'
        idx = html.index(marker)
        html = html[:idx] + section + "\n\n" + html[idx:]

    toc_li = '<li><a class="special" href="#%s">%s</a></li>' % (SEC_ID, TOC_LABEL)
    if 'href="#%s"' % SEC_ID not in html:
        anchor = '<li><a class="special" href="#sprawdz-sie">\U0001F9E0 Sprawdź się</a></li>'
        if anchor not in html:
            raise SystemExit("nie znaleziono pozycji 'Sprawdz sie' w spisie tresci")
        html = html.replace(anchor, anchor + "\n" + toc_li, 1)
    return html


# ------------------------------------------------------------ strona zbiorcza

PAGE_HEAD = """<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pytania z lat poprzednich — Toksykologia po ludzku</title>
<meta name="description" content="Wszystkie {total} pytań z zaliczeń z toksykologii weterynaryjnej — 2024/2025, 2022, 2019, 2016 i dział „Egzamin” — z odpowiedziami, filtrem po roku, wykładzie i rodzaju pytania.">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>\U0001F4DD</text></svg>">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&amp;family=Source+Sans+3:wght@400;600;700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/style.css?v={css}">
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
</head>
<body>
<header class="topbar"><div class="topbar-inner">
<a class="brand" href="index.html">\U0001F9EA Toksykologia <span>po ludzku</span></a><div class="spacer"></div>
<button class="btn" id="pdf" title="Drukuj / zapisz jako PDF (odpowiedzi będą rozwinięte)">⎙<span class="hide-sm"> Drukuj</span></button><button class="btn" id="theme" title="Jasny / ciemny motyw">◐<span class="hide-sm"> Motyw</span></button>
</div></header>

<section class="hero">
<h1>\U0001F4DD Pytania z lat poprzednich</h1>
<p class="lead">Wszystkie <b>{total}</b> pytań z zaliczeń z toksykologii weterynaryjnej — 29.11.2024, poprawka 14.01.2025, 2.12.2022, 2016, 2019 oraz dział „Egzamin” — zebrane w jednym miejscu i pogrupowane według wykładów. Pytania zamknięte mają zaznaczoną odpowiedź z klucza, otwarte — wzorcową odpowiedź. Znak <b>(?)</b> oznacza pozycję sporną.</p>
</section>

<div class="filters" id="filters">
  <div class="fsearch">
    <input type="search" id="search" placeholder="Szukaj w treści pytań i odpowiedzi…" aria-label="Szukaj w pytaniach" autocomplete="off">
    <button class="btn" id="clear" hidden title="Wyczyść wyszukiwanie">✕</button>
  </div>
  <div class="fgroup" data-group="set"><span class="flabel">Zestaw</span>{set_chips}</div>
  <div class="fgroup" data-group="lecture"><span class="flabel">Wykład</span>{lec_chips}</div>
  <div class="fgroup" data-group="type"><span class="flabel">Rodzaj</span>{typ_chips}</div>
  <div class="fbar">
    <span id="count">Wszystkie {total} pytań</span>
    <span class="spacer"></span>
    <button class="btn sm" id="expand">Rozwiń widoczne</button>
    <button class="btn sm" id="collapse">Zwiń wszystkie</button>
    <button class="btn sm" id="reset" hidden>Wyczyść filtry</button>
  </div>
</div>

<main class="qlist">
{body}
<p class="empty" id="empty" hidden>Żadne pytanie nie pasuje do wybranych filtrów. <button class="btn sm" id="reset2">Wyczyść filtry</button></p>
</main>

<footer>Notatki do nauki opracowane na podstawie slajdów i notatek z wykładów. To nie zastępuje materiałów prowadzących.</footer>
<script src="assets/app.js?v={js}"></script>
<script src="assets/pytania.js?v={pjs}"></script>
</body>
</html>
"""


def chip(group, value, label, pressed=False):
    return '<button class="chip" data-group="%s" data-value="%s" aria-pressed="%s">%s</button>' % (
        group,
        esc_attr(value),
        "true" if pressed else "false",
        label,
    )


def build_page(by_lecture, css, js, pjs):
    total = sum(len(v) for v in by_lecture.values())

    set_chips = chip("set", "", "Wszystkie", True) + "".join(
        chip("set", s, s) for s in SET_ORDER
    )
    lec_chips = chip("lecture", "", "Wszystkie", True) + "".join(
        chip("lecture", str(n), str(n)) for n in range(1, 8)
    )
    typ_chips = (
        chip("type", "", "Wszystkie", True)
        + chip("type", "z", "Zamknięte")
        + chip("type", "o", "Otwarte")
    )

    body = []
    for n in range(1, 8):
        items = by_lecture[n]
        body.append('<section class="lec" data-lecture="%d">' % n)
        body.append(
            '  <h2><span class="lecnum">Wykład %d</span> %s'
            '<a class="golink" href="wyklad-%d.html">otwórz wykład →</a></h2>'
            % (n, TITLES[n], n)
        )
        body.extend(render_q(q, lecture=n) for q in items)
        body.append("</section>")

    return PAGE_HEAD.format(
        total=total,
        css=css,
        js=js,
        pjs=pjs,
        set_chips=set_chips,
        lec_chips=lec_chips,
        typ_chips=typ_chips,
        body="\n".join(body),
    )


# ---------------------------------------------------------------------------


def bump_assets(html, css, js):
    html = re.sub(r"assets/style\.css\?v=[0-9a-f]+", "assets/style.css?v=" + css, html)
    html = re.sub(r"assets/app\.js\?v=[0-9a-f]+", "assets/app.js?v=" + js, html)
    return html


def file_hash(path):
    with open(path, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]


def main():
    css = file_hash(os.path.join(ROOT, "assets", "style.css"))
    js = file_hash(os.path.join(ROOT, "assets", "app.js"))
    pjs = file_hash(os.path.join(ROOT, "assets", "pytania.js"))

    by_lecture = {}
    for n in range(1, 8):
        with open(os.path.join(DATA, "w%d.json" % n), encoding="utf-8") as f:
            by_lecture[n] = json.load(f)

    for n in range(1, 8):
        page = os.path.join(ROOT, "wyklad-%d.html" % n)
        with open(page, encoding="utf-8") as f:
            html = f.read()
        html = inject(html, build_section(by_lecture[n], n))
        html = bump_assets(html, css, js)
        with open(page, "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        print("wyklad-%d.html  <- %3d pytan" % (n, len(by_lecture[n])))

    out = os.path.join(ROOT, "pytania.html")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(build_page(by_lecture, css, js, pjs))
    total = sum(len(v) for v in by_lecture.values())
    print("pytania.html   <- %3d pytan (strona zbiorcza)" % total)

    ip = os.path.join(ROOT, "index.html")
    with open(ip, encoding="utf-8") as f:
        html = f.read()
    with open(ip, "w", encoding="utf-8", newline="\n") as f:
        f.write(bump_assets(html, css, js))
    print("razem: %d pytan" % total)


if __name__ == "__main__":
    main()
