#!/usr/bin/env python3
"""Build data/modules.json (and cover thumbnails) for the website.

The list of modules is taken from what is actually published on the LUKI
server (mods.d.tar.gz of each repository). The local checkout of the
GermanSwordModules source repository adds the link to the sources and the
cover images.

Usage:
    python3 tools/build_catalog.py ../GermanSwordModules
    python3 tools/build_catalog.py ../GermanSwordModules --offline   # confs from the checkout only
    python3 tools/build_catalog.py ../GermanSwordModules --no-covers

Writes data/modules.json and assets/covers/<Module>.webp relative to the
site root (the parent of this tools/ directory).
"""
import argparse
import io
import json
import re
import sys
import tarfile
import urllib.request
from pathlib import Path

REPOS = ["alpha", "beta"]
LUKI = "https://sword.luki.org"
SOURCE_REPO = "https://github.com/GermanSwordModules/GermanSwordModules/tree/main"
SITE = Path(__file__).resolve().parent.parent
COVER_WIDTH = 220
ABOUT_MAX = 420

KEYS = {"Description", "ModDrv", "Category", "Lang", "Version", "DistributionLicense",
        "About", "Bibl_Author", "Bibl_Title", "Bibl_Year", "Bibl_URL", "TextSource",
        "Feature", "AndBibleProvidesReadingPlan", "LCSH"}


def parse_conf(text):
    """Minimal SWORD conf parser: first [Section], key=value, repeated keys joined."""
    name, data = None, {}
    for line in text.splitlines():
        line = line.rstrip("\r")
        if not line or line.startswith("#"):
            continue
        if name is None:
            m = re.match(r"^\[(.+)\]\s*$", line)
            if m:
                name = m.group(1).strip()
            continue
        if "=" not in line:
            continue
        key, _, val = line.partition("=")
        key = key.strip()
        if key not in KEYS:
            continue
        val = val.strip()
        if key in data and key == "Feature":
            data[key] += "," + val
        elif key not in data:
            data[key] = val
    return name, data


def rtf_to_text(s):
    s = re.sub(r"\\u(-?\d+)\??", lambda m: chr(int(m.group(1)) % 65536), s)
    s = s.replace("\\par", "\n")
    s = re.sub(r"\\(qc|pard|b0|b|i0|i)\b ?", "", s)
    s = s.replace("\\", "")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n", s).strip()
    if len(s) > ABOUT_MAX:
        cut = s.rfind(" ", 0, ABOUT_MAX)
        s = s[: cut if cut > 200 else ABOUT_MAX].rstrip(" ,.;:") + " …"
    return s


def kind_of(d):
    drv = d.get("ModDrv", "")
    cat = d.get("Category", "")
    if drv.endswith("Text"):
        return "bible"
    if "Com" in drv:
        return "commentary"
    if "LD" in drv:
        return "dictionary"
    if d.get("AndBibleProvidesReadingPlan") or cat == "And Bible":
        return "readingplan"
    if cat == "Maps":
        return "map"
    if cat == "Images":
        return "images"
    return "book"


def license_short(lic):
    l = re.sub(r"\s+", " ", lic.lower()).replace("( ", "(").replace(" )", ")")
    if not l:
        return ""
    if "cc0" in l and "cc by" not in l:
        return "CC0"
    if re.search(r"cc by-nc-nd|keine bearbeitungen|noncommercial-noderiv", l):
        return "CC BY-NC-ND"
    if re.search(r"cc by-nc-sa|noncommercial-sharealike", l):
        return "CC BY-NC-SA"
    if re.search(r"cc by-nc|noncommercial|nicht kommerziell", l):
        return "CC BY-NC"
    if re.search(r"cc by|namensnennung|attribution", l):
        return "CC BY"
    if re.search(r"public domain|gemeinfrei|^pd\b", l):
        return "Public Domain"
    if "genehmigung" in l or "permission" in l or "frei verfügbar" in l:
        return "permission"
    return "other"


def author_of(d):
    a = d.get("Bibl_Author", "").strip()
    if a.lower() in ("", "unbekannt", "diverse", "unknown", "aus der glaubensstimme"):
        return ""
    last, _, first = a.partition(" ")
    # "Agricola Johann" -> "Agricola, Johann"; leave "a Lasco Johannes", "von ..." alone
    if "," not in a and first and len(last) > 2 and last[0].isupper():
        a = f"{last}, {first}"
    return a


def published_confs(repo):
    url = f"{LUKI}/{repo}/mods.d.tar.gz"
    with urllib.request.urlopen(url, timeout=60) as r:
        blob = r.read()
    out = []
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tf:
        for m in tf.getmembers():
            if m.isfile() and m.name.endswith(".conf"):
                out.append(tf.extractfile(m).read().decode("utf-8", "replace"))
    return out


def source_index(src):
    """module name -> (repo, directory, conf path) from the source checkout."""
    idx = {}
    for repo in REPOS:
        for conf in sorted((src / repo).rglob("*.conf")):
            try:
                name, _ = parse_conf(conf.read_text("utf-8", "replace"))
            except OSError:
                continue
            if name and name not in idx:
                idx[name] = (repo, conf.parent, conf)
    return idx


def make_cover(src_dir, name, out_dir):
    covers = [p for p in src_dir.iterdir() if p.stem.lower() == "cover"
              and p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
    if not covers:
        return None
    dst = out_dir / f"{name}.webp"
    if not dst.exists() or dst.stat().st_mtime < covers[0].stat().st_mtime:
        from PIL import Image
        with Image.open(covers[0]) as im:
            im = im.convert("RGBA")
            bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
            im = Image.alpha_composite(bg, im).convert("RGB")
            h = round(im.height * COVER_WIDTH / im.width)
            im = im.resize((COVER_WIDTH, h), Image.LANCZOS)
            im.save(dst, "WEBP", quality=68, method=6)
    return f"assets/covers/{name}.webp"


def merge_variants(modules):
    """Same title + author published under several module names (e.g. X, X2,
    XUeberarbeitet): show one card, list the others as variants."""
    groups = {}
    for m in modules:
        groups.setdefault((m["title"].casefold(), m.get("author", ""), m["kind"], m.get("lang", "")), []).append(m)
    out = []
    for g in groups.values():
        if len(g) == 1:
            out.append(g[0])
            continue
        score = lambda m: (("source" in m) * 4 + ("Ueberarbeitet" in m["id"]) * 2 + ("cover" in m), -len(m["id"]))
        g.sort(key=score, reverse=True)
        main, rest = g[0], g[1:]
        main["variants"] = [{"id": v["id"], "repo": v["repo"],
                             **({"revised": True} if "Ueberarbeitet" in v["id"] else {})}
                            for v in rest]
        if "cover" not in main:
            for v in rest:
                if "cover" in v:
                    main["cover"] = v["cover"]
                    break
        out.append(main)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source", type=Path, help="checkout of GermanSwordModules")
    ap.add_argument("--offline", action="store_true", help="use confs from the checkout")
    ap.add_argument("--no-covers", action="store_true")
    args = ap.parse_args()

    src = args.source.resolve()
    idx = source_index(src)
    cover_dir = SITE / "assets" / "covers"
    cover_dir.mkdir(parents=True, exist_ok=True)

    raw = []  # (repo, conf text)
    for repo in REPOS:
        if args.offline:
            raw += [(r, c.read_text("utf-8", "replace"))
                    for r, _, c in idx.values() if r == repo]
        else:
            raw += [(repo, t) for t in published_confs(repo)]

    modules, seen, used_covers = [], set(), set()
    for repo, text in raw:
        name, d = parse_conf(text)
        if not name or name in seen:
            continue
        seen.add(name)
        title = d.get("Bibl_Title") or d.get("Description") or name
        entry = {
            "id": name,
            "title": title,
            "desc": "" if title in d.get("Description", "") else d.get("Description", ""),
            "kind": kind_of(d),
            "repo": repo,
            "lang": d.get("Lang", ""),
            "version": d.get("Version", ""),
            "license": license_short(d.get("DistributionLicense", "")),
            "licenseFull": "",
            "author": author_of(d),
            "year": d.get("Bibl_Year", ""),
            "strongs": "StrongsNumbers" in d.get("Feature", ""),
            "about": rtf_to_text(d.get("About", "")),
            "url": d.get("Bibl_URL") or d.get("TextSource", ""),
        }
        full = d.get("DistributionLicense", "").strip()
        if full and full != entry["license"]:
            entry["licenseFull"] = full
        if name in idx:
            entry["source"] = f"{SOURCE_REPO}/{idx[name][1].relative_to(src).as_posix()}"
            if not args.no_covers:
                cov = make_cover(idx[name][1], name, cover_dir)
                if cov:
                    entry["cover"] = cov
                    used_covers.add(f"{name}.webp")
        modules.append({k: v for k, v in entry.items() if v not in ("", False)})

    published = len(modules)
    modules = merge_variants(modules)
    used_covers = {m["cover"].rsplit("/", 1)[1] for m in modules if "cover" in m}

    if not args.no_covers:
        for stale in cover_dir.glob("*.webp"):
            if stale.name not in used_covers:
                stale.unlink()

    modules.sort(key=lambda m: (m["repo"], m["kind"], m["title"].casefold()))
    out = SITE / "data" / "modules.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"repos": {r: f"{LUKI}/{r}" for r in REPOS}, "published": published,
                               "modules": modules},
                              ensure_ascii=False, indent=0, separators=(",", ":")) + "\n",
                   encoding="utf-8")
    kinds = {}
    for m in modules:
        kinds[m["kind"]] = kinds.get(m["kind"], 0) + 1
    print(f"{len(modules)} modules, {len(used_covers)} covers -> {out}", file=sys.stderr)
    print("  " + ", ".join(f"{k}: {v}" for k, v in sorted(kinds.items())), file=sys.stderr)


if __name__ == "__main__":
    main()
