"""Swedish/Swahili layer for the static site.

The source pages carry German and English side by side (data-l="de" /
data-l="en"). For every other language, src/i18n/<lang>.json maps the
English inner HTML of an element (whitespace collapsed) to its translation.
build_pages.py calls localize() on each assembled page: after every
data-l="en" element with a translation it inserts a copy carrying
data-l="<lang>"; an English element left without one gets data-fb="<lang>",
so the stylesheet shows it as the fallback.

    python3 tools/i18n.py missing [sv|sw]     list untranslated English texts
    python3 tools/i18n.py stub sv             add missing keys (value "") to sv.json
"""
import html.parser
import json
import pathlib
import re
import sys

SITE = pathlib.Path(__file__).resolve().parent.parent
I18N = SITE / "src" / "i18n"
EXTRA = ["sv", "sw"]
VOID = {"img", "br", "meta", "link", "input", "hr", "source", "wbr", "area", "base", "col", "embed", "track"}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def load(lang):
    p = I18N / f"{lang}.json"
    if not p.exists():
        return {}
    return {norm(k): v for k, v in json.loads(p.read_text(encoding="utf-8")).items() if v}


class _Scan(html.parser.HTMLParser):
    """Records every element carrying data-l: tag, data-l, offsets, parent id."""

    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text = text
        self.lines = [0]
        for m in re.finditer("\n", text):
            self.lines.append(m.end())
        self.stack = []      # (tag, element index or None, child counter list)
        self.els = []        # dicts
        self.seq = 0

    def off(self):
        ln, col = self.getpos()
        return self.lines[ln - 1] + col

    def handle_starttag(self, tag, attrs):
        start = self.off()
        st = self.get_starttag_text()
        self.seq += 1
        parent = self.stack[-1][1] if self.stack else None
        a = dict(attrs)
        idx = None
        if "data-l" in a:
            idx = len(self.els)
            self.els.append({"tag": tag, "l": a["data-l"], "start": start, "inner": start + len(st),
                             "starttext": st, "parent": id(self.stack[-1]) if self.stack else 0, "seq": self.seq,
                             "end": None, "innerend": None})
        if tag in VOID:
            if idx is not None:
                self.els[idx]["end"] = self.els[idx]["innerend"] = start + len(st)
            return
        self.stack.append((tag, idx, [self.seq]))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack and self.stack[-1][0] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        pos = self.off()
        while self.stack:
            t, idx, _ = self.stack.pop()
            if idx is not None:
                e = self.els[idx]
                e["innerend"] = pos
                e["end"] = self.text.index(">", pos) + 1
            if t == tag:
                break

    def handle_data(self, d):
        if d.strip():
            self.seq += 1    # text between elements breaks a group

    def handle_comment(self, d):
        pass


def scan(text):
    s = _Scan(text)
    s.feed(text)
    s.close()
    return [e for e in s.els if e["end"] is not None]


def groups(els):
    """Consecutive data-l siblings form a group; a de element after a non-de starts a new one."""
    out, cur = [], []
    for e in sorted(els, key=lambda e: e["start"]):
        if cur and (e["parent"] != cur[-1]["parent"] or e["start"] != _gap_end(cur[-1]) or
                    (e["l"] == "de" and cur[-1]["l"] != "de")):
            out.append(cur)
            cur = []
        cur.append(e)
    if cur:
        out.append(cur)
    return out


_TEXT = None


def _gap_end(e):
    # the next sibling may follow after whitespace only
    m = re.compile(r"\s*").match(_TEXT, e["end"])
    return m.end()


def english_units(text):
    global _TEXT
    _TEXT = text
    els = scan(text)
    return els, groups(els)


def localize(text, dicts):
    """Insert sv/sw copies after English elements; mark untranslated ones as fallback."""
    els, grps = english_units(text)
    edits = []   # (offset, insert text) or (offset, replace-len, text)
    for g in grps:
        en = [e for e in g if e["l"] == "en"]
        have = {e["l"] for e in g}
        for e in en:
            key = norm(text[e["inner"]:e["innerend"]])
            fb, ins = [], ""
            for lang in EXTRA:
                if lang in have:
                    continue
                tr = dicts.get(lang, {}).get(key)
                if tr is None and key == "":
                    tr = ""
                if tr is None:
                    fb.append(lang)
                    continue
                st = e["starttext"].replace('data-l="en"', f'data-l="{lang}"', 1)
                closing = "" if e["tag"] in VOID else f"</{e['tag']}>"
                ins += st + tr + closing
            if ins:
                edits.append((e["end"], 0, ins))
            if fb:
                st = e["starttext"]
                new = st.replace('data-l="en"', f'data-l="en" data-fb="{" ".join(fb)}"', 1)
                edits.append((e["start"], len(st), new))
    for off, ln, t in sorted(edits, key=lambda x: (x[0], x[1]), reverse=True):
        text = text[:off] + t + text[off + ln:]
    return text


def localize_attrs(text, dicts):
    """data-ph-en placeholders and the title-* meta tags."""
    def ph(m):
        en = m.group(1)
        add = "".join(f' data-ph-{l}="{dicts[l][norm(en)]}"' for l in EXTRA if norm(en) in dicts.get(l, {}))
        return m.group(0) + add
    return re.sub(r'data-ph-en="([^"]*)"', ph, text)


def tr_plain(s, lang, dicts):
    return dicts.get(lang, {}).get(norm(s), s)


def all_keys():
    """English texts of every built page, in order, without duplicates."""
    keys, seen = [], set()
    for f in sorted(list(SITE.glob("*.html")) + list((SITE / "docs").glob("*.html"))):
        t = f.read_text(encoding="utf-8")
        els, grps = english_units(t)
        for g in grps:
            for e in g:
                if e["l"] == "en":
                    k = norm(t[e["inner"]:e["innerend"]])
                    if k and k not in seen:
                        seen.add(k)
                        keys.append((f.relative_to(SITE).as_posix(), k))
    return keys


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "missing"
    langs = sys.argv[2:] or EXTRA
    if cmd == "missing":
        for lang in langs:
            d = load(lang)
            # guide chapter bodies are left in English on purpose
            miss = [(f, k) for f, k in all_keys() if k not in d
                    and not (f.startswith("docs/") and f != "docs/index.html" and len(k) > 400)]
            by = {}
            for f, k in miss:
                by.setdefault(f, 0)
                by[f] += 1
            print(lang, sum(by.values()), "missing:", ", ".join(f"{f} {n}" for f, n in by.items()))
