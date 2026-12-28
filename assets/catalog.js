/* Module catalogue: loads data/modules.json, filters, renders cards and a detail dialog. */
(function () {
  "use strict";
  var PAGE = 60;
  var L = {
    de: {
      kinds: { all: "Alle", bible: "Bibeln", commentary: "Kommentare", dictionary: "Wörterbücher", book: "Bücher",
        readingplan: "Lesepläne", map: "Karten", images: "Bilder" },
      kind1: { bible: "Bibel", commentary: "Kommentar", dictionary: "Wörterbuch", book: "Buch", readingplan: "Leseplan", map: "Karte", images: "Bilder" },
      langs: { de: "Deutsch", grc: "Altgriechisch", hbo: "Hebräisch", en: "Englisch", fa: "Persisch" },
      allRepos: "Alle Stufen", allLangs: "Alle Sprachen", allLic: "Alle Lizenzen",
      sortTitle: "Nach Titel", sortAuthor: "Nach Autor",
      shown: function (n, t) { return n === t ? t.toLocaleString("de-DE") + " Module" : n.toLocaleString("de-DE") + " von " + t.toLocaleString("de-DE") + " Modulen"; },
      more: "Weitere anzeigen", none: "Keine Module gefunden. Suchbegriff oder Filter ändern.",
      module: "Modulname", type: "Art", stage: "Stufe", lang: "Sprache", version: "Version", license: "Lizenz",
      strongs: "Strong-Nummern", yes: "ja", download: "Paket herunterladen (.zip)", sources: "Quelltext (OSIS/XML)",
      origin: "Vorlage", close: "Schließen", permission: "mit Genehmigung", other: "siehe Modul",
      variants: "Auch veröffentlicht als:", revised: "überarbeitete Fassung",
      hint: "Installation am einfachsten über das Repository in Phos, AndBible, BibleTime oder Xiphos."
    },
    en: {
      kinds: { all: "All", bible: "Bibles", commentary: "Commentaries", dictionary: "Dictionaries", book: "Books",
        readingplan: "Reading plans", map: "Maps", images: "Images" },
      kind1: { bible: "Bible", commentary: "Commentary", dictionary: "Dictionary", book: "Book", readingplan: "Reading plan", map: "Map", images: "Images" },
      langs: { de: "German", grc: "Ancient Greek", hbo: "Hebrew", en: "English", fa: "Persian" },
      allRepos: "All stages", allLangs: "All languages", allLic: "All licences",
      sortTitle: "By title", sortAuthor: "By author",
      shown: function (n, t) { return n === t ? t.toLocaleString("en-US") + " modules" : n.toLocaleString("en-US") + " of " + t.toLocaleString("en-US") + " modules"; },
      more: "Show more", none: "No modules found. Change the search or the filters.",
      module: "Module name", type: "Type", stage: "Stage", lang: "Language", version: "Version", license: "Licence",
      strongs: "Strong's numbers", yes: "yes", download: "Download package (.zip)", sources: "Sources (OSIS/XML)",
      origin: "Original source", close: "Close", permission: "by permission", other: "see module",
      variants: "Also published as:", revised: "revised edition",
      hint: "The easiest way to install is via the repository in Phos, AndBible, BibleTime or Xiphos."
    },
    sv: {
      kinds: { all: "Alla", bible: "Biblar", commentary: "Kommentarer", dictionary: "Ordböcker", book: "Böcker",
        readingplan: "Läsplaner", map: "Kartor", images: "Bilder" },
      kind1: { bible: "Bibel", commentary: "Kommentar", dictionary: "Ordbok", book: "Bok", readingplan: "Läsplan", map: "Karta", images: "Bilder" },
      langs: { de: "Tyska", grc: "Forngrekiska", hbo: "Hebreiska", en: "Engelska", fa: "Persiska" },
      allRepos: "Alla stadier", allLangs: "Alla språk", allLic: "Alla licenser",
      sortTitle: "Efter titel", sortAuthor: "Efter författare",
      shown: function (n, t) { return n === t ? t.toLocaleString("sv-SE") + " moduler" : n.toLocaleString("sv-SE") + " av " + t.toLocaleString("sv-SE") + " moduler"; },
      more: "Visa fler", none: "Inga moduler hittades. Ändra sökningen eller filtren.",
      module: "Modulnamn", type: "Typ", stage: "Stadium", lang: "Språk", version: "Version", license: "Licens",
      strongs: "Strongs nummer", yes: "ja", download: "Ladda ner paket (.zip)", sources: "Källtext (OSIS/XML)",
      origin: "Förlaga", close: "Stäng", permission: "med tillstånd", other: "se modulen",
      variants: "Även publicerad som:", revised: "reviderad utgåva",
      hint: "Enklast installerar du via förrådet i Phos, AndBible, BibleTime eller Xiphos."
    },
    sw: {
      kinds: { all: "Zote", bible: "Biblia", commentary: "Ufafanuzi", dictionary: "Kamusi", book: "Vitabu",
        readingplan: "Mipango ya kusoma", map: "Ramani", images: "Picha" },
      kind1: { bible: "Biblia", commentary: "Ufafanuzi", dictionary: "Kamusi", book: "Kitabu", readingplan: "Mpango wa kusoma", map: "Ramani", images: "Picha" },
      langs: { de: "Kijerumani", grc: "Kigiriki cha kale", hbo: "Kiebrania", en: "Kiingereza", fa: "Kiajemi" },
      allRepos: "Hatua zote", allLangs: "Lugha zote", allLic: "Leseni zote",
      sortTitle: "Kwa kichwa", sortAuthor: "Kwa mwandishi",
      shown: function (n, t) { return n === t ? "Moduli " + t.toLocaleString("sw-TZ") : "Moduli " + n.toLocaleString("sw-TZ") + " kati ya " + t.toLocaleString("sw-TZ"); },
      more: "Onyesha zaidi", none: "Hakuna moduli zilizopatikana. Badilisha utafutaji au vichujio.",
      module: "Jina la moduli", type: "Aina", stage: "Hatua", lang: "Lugha", version: "Toleo", license: "Leseni",
      strongs: "Namba za Strong", yes: "ndiyo", download: "Pakua kifurushi (.zip)", sources: "Msimbo chanzo (OSIS/XML)",
      origin: "Chanzo asili", close: "Funga", permission: "kwa ruhusa", other: "tazama moduli",
      variants: "Pia imechapishwa kama:", revised: "toleo lililorekebishwa",
      hint: "Njia rahisi zaidi ya kusakinisha ni kupitia hazina katika Phos, AndBible, BibleTime au Xiphos."
    }
  };
  var KIND_ORDER = ["all", "bible", "commentary", "dictionary", "readingplan", "map", "images", "book"];
  var KIND_COLOR = { bible: "#1f4e79", commentary: "#7a3e9d", dictionary: "#2f7d4f", book: "#9a5b13", readingplan: "#b03a48", map: "#0f7c86", images: "#5f6b2a" };

  var all = [], view = [], shown = 0, state = { q: "", kind: "all", repo: "", lang: "", lic: "", sort: "title" };
  var $ = function (id) { return document.getElementById(id); };
  function S() { return L[PhosSite.lang()] || L.en; }
  function norm(s) { return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/ß/g, "ss"); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function safeUrl(u) { return /^https?:\/\//i.test(u || "") ? u : ""; }
  function licLabel(l) { var s = S(); return l === "permission" ? s.permission : l === "other" ? s.other : l; }
  function initial(m) { var t = (m.author || m.title || m.id).replace(/^[^A-Za-zÄÖÜäöüΑ-ωא-ת]+/, ""); return (t[0] || "?").toUpperCase(); }

  function coverHtml(m, cls) {
    if (m.cover) return '<img class="' + cls + '" src="' + esc(m.cover) + '" alt="" loading="lazy" width="72" height="100">';
    return '<div class="' + cls + ' gen" aria-hidden="true" style="background:' + (KIND_COLOR[m.kind] || "#555") + '">' + esc(initial(m)) + "</div>";
  }

  function buildControls() {
    var s = S(), counts = { all: all.length };
    all.forEach(function (m) { counts[m.kind] = (counts[m.kind] || 0) + 1; });
    $("kind-chips").innerHTML = KIND_ORDER.filter(function (k) { return counts[k]; }).map(function (k) {
      return '<button type="button" class="chip" data-kind="' + k + '" aria-pressed="' + (state.kind === k) + '">' + esc(s.kinds[k]) + '<span class="n">' + counts[k] + "</span></button>";
    }).join("");
    var langs = {}, lics = {};
    all.forEach(function (m) { if (m.lang) langs[m.lang] = 1; if (m.license) lics[m.license] = 1; });
    $("f-repo").innerHTML = '<option value="">' + s.allRepos + '</option><option value="alpha">Alpha</option><option value="beta">Beta</option>';
    $("f-lang").innerHTML = '<option value="">' + s.allLangs + "</option>" + Object.keys(langs).sort(function (a, b) { return a === "de" ? -1 : b === "de" ? 1 : a < b ? -1 : 1; })
      .map(function (l) { return '<option value="' + l + '">' + esc(s.langs[l] || l) + "</option>"; }).join("");
    $("f-lic").innerHTML = '<option value="">' + s.allLic + "</option>" + Object.keys(lics).sort().map(function (l) { return '<option value="' + esc(l) + '">' + esc(licLabel(l)) + "</option>"; }).join("");
    $("f-sort").innerHTML = '<option value="title">' + s.sortTitle + '</option><option value="author">' + s.sortAuthor + "</option>";
    $("f-repo").value = state.repo; $("f-lang").value = state.lang; $("f-lic").value = state.lic; $("f-sort").value = state.sort;
  }

  function apply() {
    var words = norm(state.q).split(/\s+/).filter(Boolean);
    view = all.filter(function (m) {
      if (state.kind !== "all" && m.kind !== state.kind) return false;
      if (state.repo && m.repo !== state.repo) return false;
      if (state.lang && m.lang !== state.lang) return false;
      if (state.lic && m.license !== state.lic) return false;
      for (var i = 0; i < words.length; i++) if (m._hay.indexOf(words[i]) < 0) return false;
      return true;
    });
    var key = state.sort === "author" ? "_sa" : "_st";
    view.sort(function (a, b) { return a[key] < b[key] ? -1 : a[key] > b[key] ? 1 : 0; });
    shown = 0;
    $("mods").innerHTML = "";
    renderMore();
  }

  function renderMore() {
    var s = S(), html = "";
    view.slice(shown, shown + PAGE).forEach(function (m) {
      html += '<button type="button" class="mod" data-id="' + esc(m.id) + '">' + coverHtml(m, "cv") + "<div><h3>" + esc(m.title) + "</h3>" +
        (m.author ? '<div class="by">' + esc(m.author) + "</div>" : "") + '<div class="meta">' +
        '<span class="badge">' + esc(s.kind1[m.kind] || m.kind) + "</span>" +
        '<span class="badge ' + (m.repo === "beta" ? "amber" : "ok") + '">' + esc(m.repo) + "</span>" +
        (m.lang && m.lang !== "de" ? '<span class="badge">' + esc(s.langs[m.lang] || m.lang) + "</span>" : "") +
        (m.license && m.license !== "Public Domain" ? '<span class="badge amber">' + esc(licLabel(m.license)) + "</span>" : "") +
        "</div></div></button>";
    });
    $("mods").insertAdjacentHTML("beforeend", html);
    shown = Math.min(shown + PAGE, view.length);
    $("result-info").textContent = view.length ? s.shown(view.length, all.length) : s.none;
    $("more").hidden = shown >= view.length;
    $("more").textContent = s.more;
  }

  function variantsHtml(m) {
    if (!m.variants || !m.variants.length) return "";
    var s = S();
    return '<div style="margin-top:16px"><div class="small muted">' + esc(s.variants) + '</div><ul class="small" style="margin:6px 0 0;padding-left:18px">' +
      m.variants.map(function (v) {
        return '<li><a href="https://sword.luki.org/' + esc(v.repo) + "/packages/" + encodeURIComponent(v.id) + '.zip"><code>' + esc(v.id) + "</code></a>" +
          (v.revised ? " · " + esc(s.revised) : "") + "</li>";
      }).join("") + "</ul></div>";
  }

  function openDetail(id) {
    var m = all.find(function (x) { return x.id === id || (x.variants || []).some(function (v) { return v.id === id; }); });
    if (!m) return;
    var s = S(), dl = "";
    function row(k, v) { if (v) dl += "<dt>" + esc(k) + "</dt><dd>" + v + "</dd>"; }
    row(s.module, "<code>" + esc(m.id) + "</code>");
    row(s.type, esc(s.kind1[m.kind] || m.kind));
    row(s.stage, esc(m.repo));
    row(s.lang, esc(s.langs[m.lang] || m.lang));
    row(s.version, esc(m.version));
    row(s.license, esc(m.licenseFull || licLabel(m.license)));
    if (m.strongs) row(s.strongs, s.yes);
    var origin = safeUrl(m.url);
    var cov = m.cover ? '<img class="cv" src="' + esc(m.cover) + '" alt="">' : coverHtml(m, "cv").replace('class="cv gen"', 'class="cv gen" style="height:190px;font-size:3rem;border-radius:6px;background:' + (KIND_COLOR[m.kind] || "#555") + '"');
    $("detail-body").innerHTML = "<div>" + cov + "</div><div><h2>" + esc(m.title) + "</h2>" +
      (m.author ? '<div class="muted">' + esc(m.author) + (m.year ? " · " + esc(m.year) : "") + "</div>" : "") +
      (m.desc ? '<p class="small muted" style="margin-top:6px">' + esc(m.desc) + "</p>" : "") +
      "<dl>" + dl + "</dl>" + (m.about ? '<div class="about">' + esc(m.about) + "</div>" : "") +
      '<div class="btn-row">' +
      '<a class="btn primary" href="https://sword.luki.org/' + esc(m.repo) + "/packages/" + encodeURIComponent(m.id) + '.zip">' + esc(s.download) + "</a>" +
      (m.source ? '<a class="btn ghost" href="' + esc(m.source) + '" rel="noopener">' + esc(s.sources) + "</a>" : "") +
      (origin ? '<a class="btn ghost" href="' + esc(origin) + '" rel="noopener nofollow">' + esc(s.origin) + "</a>" : "") +
      "</div>" + variantsHtml(m) + '<p class="small muted" style="margin-top:14px">' + esc(s.hint) + "</p></div>";
    $("detail-close").setAttribute("aria-label", s.close);
    var d = $("detail");
    if (!d.open) d.showModal();
    if (location.hash !== "#" + encodeURIComponent(m.id)) history.replaceState(null, "", "#" + encodeURIComponent(m.id));
  }

  function fromHash() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (id) openDetail(id);
  }

  document.addEventListener("DOMContentLoaded", function () {
    var q = $("f-q"), timer;
    q.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(function () { state.q = q.value; apply(); }, 120); });
    ["repo", "lang", "lic", "sort"].forEach(function (k) {
      $("f-" + k).addEventListener("change", function (e) { state[k] = e.target.value; apply(); });
    });
    $("kind-chips").addEventListener("click", function (e) {
      var b = e.target.closest("[data-kind]"); if (!b) return;
      state.kind = b.getAttribute("data-kind");
      this.querySelectorAll(".chip").forEach(function (c) { c.setAttribute("aria-pressed", c === b ? "true" : "false"); });
      apply();
    });
    $("more").addEventListener("click", renderMore);
    $("mods").addEventListener("click", function (e) { var b = e.target.closest(".mod"); if (b) openDetail(b.getAttribute("data-id")); });
    var d = $("detail");
    $("detail-close").addEventListener("click", function () { d.close(); });
    d.addEventListener("click", function (e) { if (e.target === d) d.close(); });
    d.addEventListener("close", function () { history.replaceState(null, "", location.pathname + location.search); });
    window.addEventListener("hashchange", fromHash);

    fetch("data/modules.json").then(function (r) { return r.json(); }).then(function (data) {
      all = data.modules;
      all.forEach(function (m) {
        m._hay = norm([m.title, m.author, m.id, m.desc, m.year].concat((m.variants || []).map(function (v) { return v.id; })).join(" "));
        m._st = norm(m.title);
        m._sa = norm((m.author || "~") + " " + m.title);
      });
      var p = new URLSearchParams(location.search);
      if (p.get("q")) { state.q = p.get("q"); q.value = state.q; }
      if (p.get("kind")) state.kind = p.get("kind");
      buildControls(); apply(); fromHash();
    }).catch(function () { $("result-info").textContent = "data/modules.json could not be loaded."; });

    document.addEventListener("langchange", function () {
      if (!all.length) return;
      buildControls(); apply();
      if (d.open) fromHash();
    });
  });
})();
