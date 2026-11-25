# -*- coding: utf-8 -*-
"""Wstrzykuje zakladke "Pytania z lat poprzednich" do stron wykladow.

Dane: tools/pytania/w<N>.json  ->  sekcja #pytania-z-lat w wyklad-<N>.html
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

INTRO = (
    "Pytania z zaliczeń 2024/2025, 2022, 2019 i 2016 oraz z działu „Egzamin”, "
    "wybrane do tematu tego wykładu. Odpowiedzi według klucza z opracowania "
    "<em>Toksykologia — pytania z poprzednich lat</em>; znak <b>(?)</b> oznacza pozycję sporną, "
    "opisaną pod pytaniem."
)


def esc_attr(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def render_closed(q):
    out = []
    tag = q["src"]
    out.append('  <details class="q">')
    out.append(
        '    <summary>%s <span class="tag">%s</span></summary>' % (q["q"], esc_attr(tag))
    )
    if q.get("opts"):
        good = set(q.get("good") or [])
        out.append('    <ul class="opt">')
        for letter, text in q["opts"]:
            cls = ' class="good"' if letter in good else ""
            out.append("      <li%s><b>%s)</b> %s</li>" % (cls, letter, text))
        out.append("    </ul>")
    ans = q.get("ans")
    if ans:
        out.append('    <p class="ans"><b>Odpowiedź:</b> %s</p>' % ans)
    if q.get("note"):
        out.append('    <p class="note">%s</p>' % q["note"])
    out.append("  </details>")
    return "\n".join(out)


def render_open(q):
    out = []
    out.append('  <details class="q">')
    out.append(
        '    <summary>%s <span class="tag">%s</span></summary>'
        % (q["q"], esc_attr(q["src"]))
    )
    out.append('    <p class="ans">%s</p>' % q["ans"])
    if q.get("note"):
        out.append('    <p class="note">%s</p>' % q["note"])
    out.append("  </details>")
    return "\n".join(out)


def build_section(items):
    closed = [q for q in items if q["type"] == "z"]
    openq = [q for q in items if q["type"] == "o"]
    parts = ['<section class="quiz exam" id="%s">' % SEC_ID]
    parts.append("  <h2>%s</h2>" % SEC_TITLE)
    parts.append('  <p class="intro">%s</p>' % INTRO)
    if closed:
        parts.append(
            "  <h3>Pytania zamknięte <span class=\"count\">%d</span></h3>" % len(closed)
        )
        parts.extend(render_closed(q) for q in closed)
    if openq:
        parts.append(
            "  <h3>Pytania otwarte i krótkiej odpowiedzi <span class=\"count\">%d</span></h3>"
            % len(openq)
        )
        parts.extend(render_open(q) for q in openq)
    parts.append("</section>")
    return "\n".join(parts)


def inject(html, section):
    # 1. sekcja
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

    # 2. spis tresci
    toc_li = '<li><a class="special" href="#%s">%s</a></li>' % (SEC_ID, TOC_LABEL)
    if 'href="#%s"' % SEC_ID not in html:
        anchor = '<li><a class="special" href="#sprawdz-sie">\U0001F9E0 Sprawdź się</a></li>'
        if anchor not in html:
            raise SystemExit("nie znaleziono pozycji 'Sprawdz sie' w spisie tresci")
        html = html.replace(anchor, anchor + "\n" + toc_li, 1)
    return html


def bump_assets(html, css_v, js_v):
    html = re.sub(r'assets/style\.css\?v=[0-9a-f]+', "assets/style.css?v=" + css_v, html)
    html = re.sub(r'assets/app\.js\?v=[0-9a-f]+', "assets/app.js?v=" + js_v, html)
    return html


def file_hash(path):
    with open(path, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]


def main():
    css_v = file_hash(os.path.join(ROOT, "assets", "style.css"))
    js_v = file_hash(os.path.join(ROOT, "assets", "app.js"))
    total = 0
    for n in range(1, 8):
        data_path = os.path.join(DATA, "w%d.json" % n)
        with open(data_path, encoding="utf-8") as f:
            items = json.load(f)
        page = os.path.join(ROOT, "wyklad-%d.html" % n)
        with open(page, encoding="utf-8") as f:
            html = f.read()
        html = inject(html, build_section(items))
        html = bump_assets(html, css_v, js_v)
        with open(page, "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        total += len(items)
        print("wyklad-%d.html  <- %3d pytan" % (n, len(items)))

    # index.html tylko cache-busting
    ip = os.path.join(ROOT, "index.html")
    with open(ip, encoding="utf-8") as f:
        html = f.read()
    with open(ip, "w", encoding="utf-8", newline="\n") as f:
        f.write(bump_assets(html, css_v, js_v))
    print("razem: %d pytan" % total)


if __name__ == "__main__":
    main()
