# germanswordmodules.github.io

Website of the **German Sword Modules** and home of **Phos** (Desktop, Mobile, Nextcloud).
Plain static HTML/CSS/JS, served by GitHub Pages. No build step and no external requests.

The modules themselves are hosted by [LUKI e.V.](https://luki.org/):
`https://sword.luki.org/alpha` and `https://sword.luki.org/beta`.
Their sources live in [GermanSwordModules](https://github.com/GermanSwordModules/GermanSwordModules).

## Layout

| Path | Content |
|---|---|
| `index.html`, `phos.html`, `modules.html`, `contribute.html` | pages, German and English in one file (`data-l="de"` / `data-l="en"`) |
| `assets/style.css` | design tokens, light/dark theme, layout |
| `assets/site.js` | language and theme switch, menu, copy buttons, gallery, cover strip |
| `assets/catalog.js` | module catalogue (search, filters, detail dialog) |
| `assets/img/` | logo, desktop screenshots (`desktop-*.webp`) |
| `assets/covers/` | generated cover thumbnails |
| `data/modules.json` | generated catalogue data |
| `tools/build_catalog.py` | generator for the two items above |

Header and footer are repeated in every page; change them in all four files.

## Updating the catalogue

```sh
python3 tools/build_catalog.py ../GermanSwordModules            # module list from sword.luki.org
python3 tools/build_catalog.py ../GermanSwordModules --offline  # module list from the checkout only
```

The script reads `mods.d.tar.gz` of both LUKI repositories, adds source links and cover
images from the local checkout, folds modules that are published several times under
different names (same title, author and language) into one entry, and writes
`data/modules.json` plus `assets/covers/*.webp`. Needs Python 3 and Pillow.

## Local preview

```sh
python3 -m http.server 8000   # then open http://localhost:8000/
```

`?lang=en` / `?lang=de` forces the language.
