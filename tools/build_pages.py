#!/usr/bin/env python3
"""Assemble the static pages from src/ into the site root.

    python3 tools/build_pages.py

src/partials/head.html and foot.html wrap every page; src/pages/<name>.html
is the page body, src/pages/docs/<name>.html a chapter of the guide. The
generated .html files are committed, GitHub Pages serves them as they are.

Placeholders: {{ROOT}} (relative path to the site root), {{TITLE_DE}},
{{TITLE_EN}}, {{TITLE_SV}}, {{TITLE_SW}}, {{HREFLANG}}, {{DESC}},
{{EXTRA_HEAD}}, {{EXTRA_FOOT}}, {{CUR_<nav id>}}.

Swedish and Swahili come from src/i18n/<lang>.json (see tools/i18n.py);
whatever is not translated there shows in English.
"""
import html
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import i18n  # noqa: E402

SITE = pathlib.Path(__file__).resolve().parent.parent
SRC = SITE / "src"
BRAND = "Phos φῶς"

# name: (title de, title en, description, nav id, extra head)
PAGES = {
    "index": ("Phos φῶς – App & zusätzliche Module", "Phos φῶς – app & additional modules",
              "Phos – freie Bibelstudien-Software für Desktop, Android und Nextcloud – und die German Sword Modules: über 1.500 freie deutsche SWORD-Module.",
              "index", ""),
    "phos": ("Phos φῶς – Desktop, Mobile, Nextcloud", "Phos φῶς – desktop, mobile, Nextcloud",
             "Phos Desktop, Phos Mobile und Phos Nextcloud: freie Bibelstudien-Software mit Synchronisation über die eigene Nextcloud.",
             "phos", ""),
    "features": ("Funktionen · " + BRAND, "Features · " + BRAND,
                 "Was Phos kann: für Pfarrer und Gemeinden, für Wissenschaft und Studium, für Bibelleser. Lokale KI, offene Synchronisation, Desktop, Mobile und Nextcloud im Zusammenspiel.",
                 "features", ""),
    "modules": ("Modulkatalog · " + BRAND, "Module catalogue · " + BRAND,
                "Katalog aller German Sword Modules: Bibeln, Kommentare, Lexika, Bücher, Karten und Lesepläne für AndBible, BibleTime, Xiphos und Phos.",
                "modules", '<script src="{{ROOT}}assets/catalog.js" defer></script>'),
    "sources": ("Quellen & Lizenzen · " + BRAND, "Sources & licences · " + BRAND,
                "Woher die Daten in Phos kommen: Grundtexte, Interlinear, Synopse, Atlas, Personen und Orte aus freien Projekten und offenen Datensätzen, mit Lizenzen.",
                "sources", ""),
    "contribute": ("Mitmachen · " + BRAND, "Contribute · " + BRAND,
                   "Fehler melden, Korrektur lesen, Module bauen: so hilfst du bei den German Sword Modules und bei Phos.",
                   "contribute", ""),
}

# Guide chapters in reading order: (file, group, title de, title en)
DOCS = [
    ("index", "", "Handbuch", "Guide"),
    ("desktop-start", "desktop", "Erste Schritte", "Getting started"),
    ("desktop-oberflaeche", "desktop", "Oberfläche & Tastenkürzel", "Interface & shortcuts"),
    ("desktop-lesen", "desktop", "Lesen & Bibliothek", "Reading & library"),
    ("desktop-suchen", "desktop", "Suchen & Fakten", "Search & facts"),
    ("desktop-grundtext", "desktop", "Grundtext & Wortstudie", "Original languages & word study"),
    ("desktop-werkzeuge", "desktop", "Startseite, Lesepläne, Gebet, Synopse, Atlas", "Start page, reading plans, prayer, synopsis, atlas"),
    ("desktop-arbeiten", "desktop", "Exegese, Projekte, Predigt, Präsentation", "Exegesis, projects, sermons, slides"),
    ("desktop-predigt", "desktop", "Predigt vorbereiten", "Preparing a sermon"),
    ("desktop-literatur", "desktop", "Literatur & eigene Werke", "Literature & my works"),
    ("desktop-ki", "desktop", "KI-Assistent", "AI assistant"),
    ("desktop-sync", "desktop", "Synchronisierung", "Synchronisation"),
    ("desktop-einstellungen", "desktop", "Module & Einstellungen", "Modules & settings"),
    ("desktop-daten", "desktop", "Daten, Sicherung, Fehlersuche", "Data, backup, troubleshooting"),
    ("mobile-start", "mobile", "Erste Schritte", "Getting started"),
    ("mobile-lesen", "mobile", "Lesen", "Reading"),
    ("mobile-entdecken", "mobile", "Suchen & Entdecken", "Search & discover"),
    ("mobile-daten", "mobile", "Meine Daten", "My data"),
    ("mobile-sync", "mobile", "Synchronisation", "Synchronisation"),
    ("mobile-einstellungen", "mobile", "Einstellungen & Grenzen", "Settings & limits"),
    ("nextcloud-installation", "nextcloud", "Installation (Admin)", "Installation (admin)"),
    ("nextcloud-einrichten", "nextcloud", "Geräte verbinden", "Connecting devices"),
    ("nextcloud-web", "nextcloud", "Die Weboberfläche", "The web interface"),
    ("nextcloud-teilen", "nextcloud", "Teilen, Konflikte, Geräte", "Sharing, conflicts, devices"),
    ("autoren", "autoren", "Eigene Module für Phos", "Your own modules for Phos"),
]
GROUPS = {"desktop": "Phos Desktop", "mobile": "Phos Mobile", "nextcloud": "Phos Nextcloud",
          "autoren": ("Für Modulautoren", "For module authors")}
NAV_IDS = ["index", "phos", "features", "docs", "modules", "contribute", "sources"]


def bil(de, en):
    return f'<span data-l="de">{html.escape(de)}</span><span data-l="en">{html.escape(en)}</span>'


BASE_URL = "https://germanswordmodules.github.io/"
DICTS = {l: i18n.load(l) for l in i18n.EXTRA}


def tr_title(title_en, lang):
    """Translate a page title part by part ("Features · Phos φῶς")."""
    def one(p):
        t = DICTS.get(lang, {}).get(i18n.norm(html.escape(p, quote=False)))
        return html.unescape(t) if t else p
    return " · ".join(one(p) for p in title_en.split(" · "))


def render(head, foot, body, root, title_de, title_en, desc, nav, extra_head="", path=""):
    alt = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{BASE_URL}{path}?lang={l}">' for l in ["de", "en"] + i18n.EXTRA)
    alt += f'\n<link rel="alternate" hreflang="x-default" href="{BASE_URL}{path}">'
    h = (head.replace("{{TITLE_DE}}", html.escape(title_de)).replace("{{TITLE_EN}}", html.escape(title_en))
         .replace("{{TITLE_SV}}", html.escape(tr_title(title_en, "sv")))
         .replace("{{TITLE_SW}}", html.escape(tr_title(title_en, "sw")))
         .replace("{{HREFLANG}}", alt)
         .replace("{{DESC}}", html.escape(desc)).replace("{{EXTRA_HEAD}}", extra_head))
    for n in NAV_IDS:
        h = h.replace("{{CUR_%s}}" % n, ' aria-current="page"' if n == nav else "")
    out = (h + body + foot.replace("{{EXTRA_FOOT}}", "")).replace("{{ROOT}}", root)
    return i18n.localize_attrs(i18n.localize(out, DICTS), DICTS)


def docs_nav(current):
    parts, group = ['<nav class="docs-nav" aria-label="Handbuch / Guide"><details open><summary>' + bil("Kapitel", "Chapters") + '</summary>',
                    f'<a href="index.html"{" aria-current=\"page\"" if current == "index" else ""}>{bil("Übersicht", "Overview")}</a>'], None
    for f, g, de, en in DOCS[1:]:
        if g != group:
            if group:
                parts.append("</div>")
            gn = GROUPS[g]
            parts.append(f'<div class="docs-group"><h4>{bil(*gn) if isinstance(gn, tuple) else gn}</h4>')
            group = g
        cur = ' aria-current="page"' if f == current else ""
        parts.append(f'<a href="{f}.html"{cur}>{bil(de, en)}</a>')
    parts.append("</div></details></nav>")
    return "\n".join(parts)


def pager(i):
    links = []
    if i > 0:
        f, g, de, en = DOCS[i - 1]
        links.append(f'<a class="prev" href="{f}.html"><small>{bil("Zurück", "Previous")}</small>{bil(de, en)}</a>')
    else:
        links.append("<span></span>")
    if i + 1 < len(DOCS):
        f, g, de, en = DOCS[i + 1]
        links.append(f'<a class="next" href="{f}.html"><small>{bil("Weiter", "Next")}</small>{bil(de, en)}</a>')
    return '<div class="pager">' + "".join(links) + "</div>"


def main():
    head = (SRC / "partials" / "head.html").read_text(encoding="utf-8")
    foot = (SRC / "partials" / "foot.html").read_text(encoding="utf-8")
    written = []
    for name, (tde, ten, desc, nav, xh) in PAGES.items():
        body = (SRC / "pages" / f"{name}.html").read_text(encoding="utf-8")
        (SITE / f"{name}.html").write_text(render(head, foot, body, "", tde, ten, desc, nav, xh, f"{name}.html" if name != "index" else ""), encoding="utf-8")
        written.append(f"{name}.html")
    (SITE / "docs").mkdir(exist_ok=True)
    for i, (f, g, de, en) in enumerate(DOCS):
        body = (SRC / "pages" / "docs" / f"{f}.html").read_text(encoding="utf-8")
        gn = GROUPS.get(g, "")
        gde, gen = gn if isinstance(gn, tuple) else (gn, gn)
        crumb = f'<div class="eyebrow">{bil(gde, gen) if gde != gen else gde}</div>' if g else ""
        only = ('<div class="note" data-l="sv"><p>Det här kapitlet finns ännu bara på tyska och engelska.</p></div>'
                '<div class="note" data-l="sw"><p>Sura hii kwa sasa inapatikana kwa Kijerumani na Kiingereza tu.</p></div>') if g else ""
        wrapped = (f'<div class="wrap docs">{docs_nav(f)}<article class="doc">{crumb}{only}{body}'
                   f'{pager(i)}</article></div>')
        tde = f"{de} · {gde} · {BRAND}" if g else f"Handbuch · {BRAND}"
        ten = f"{en} · {gen} · {BRAND}" if g else f"Guide · {BRAND}"
        desc = f"Phos-Handbuch: {de}" + (f" ({gde})" if g else "")
        (SITE / "docs" / f"{f}.html").write_text(render(head, foot, wrapped, "../", tde, ten, desc, "docs", path=f"docs/{f}.html"), encoding="utf-8")
        written.append(f"docs/{f}.html")
    print(f"{len(written)} pages written")


if __name__ == "__main__":
    main()
