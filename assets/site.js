/* Shared behaviour: language, theme, mobile menu, copy buttons, galleries, cover wall. */
(function () {
  "use strict";
  var root = document.documentElement;

  function store(key, val) {
    try {
      if (val === undefined) return localStorage.getItem(key);
      if (val === null) localStorage.removeItem(key); else localStorage.setItem(key, val);
    } catch (e) { return null; }
  }

  /* ---- language ---- */
  function initialLang() {
    var q = new URLSearchParams(location.search).get("lang");
    if (q === "de" || q === "en") { store("lang", q); return q; }
    var s = store("lang");
    if (s === "de" || s === "en") return s;
    return /^de\b/i.test(navigator.language || "de") ? "de" : "en";
  }
  var T = {
    de: { copied: "Kopiert", copy: "Kopieren", theme: "Darstellung wechseln", menu: "Menü" },
    en: { copied: "Copied", copy: "Copy", theme: "Toggle theme", menu: "Menu" }
  };
  function setLang(l) {
    root.dataset.lang = l;
    root.lang = l;
    document.querySelectorAll("[data-t]").forEach(function (el) {
      var k = el.getAttribute("data-t"), v = (T[l] || {})[k];
      if (v) { if (el.hasAttribute("aria-label")) el.setAttribute("aria-label", v); else el.textContent = v; }
    });
    document.querySelectorAll("[data-ph-" + l + "]").forEach(function (el) {
      el.setAttribute("placeholder", el.getAttribute("data-ph-" + l));
    });
    var title = document.querySelector("meta[name='title-" + l + "']");
    if (title) document.title = title.content;
    var btn = document.getElementById("lang-btn");
    if (btn) { btn.textContent = l === "de" ? "EN" : "DE"; btn.setAttribute("aria-label", l === "de" ? "Switch to English" : "Auf Deutsch umschalten"); }
    document.dispatchEvent(new CustomEvent("langchange", { detail: l }));
  }
  window.PhosSite = {
    lang: function () { return root.dataset.lang || "de"; },
    t: function (k) { return (T[root.dataset.lang] || T.de)[k] || k; },
    toast: toast
  };
  setLang(initialLang());

  /* ---- theme ---- */
  var THEMES = ["auto", "light", "dark"];
  function setTheme(t) {
    if (t === "auto") root.removeAttribute("data-theme"); else root.setAttribute("data-theme", t);
    var b = document.getElementById("theme-btn");
    if (b) b.textContent = t === "dark" ? "☾" : t === "light" ? "☀" : "◐";
  }
  setTheme(store("theme") || "auto");

  /* ---- toast ---- */
  var toastEl;
  function toast(msg) {
    if (!toastEl) { toastEl = document.createElement("div"); toastEl.className = "toast"; toastEl.setAttribute("role", "status"); document.body.appendChild(toastEl); }
    toastEl.textContent = msg; toastEl.classList.add("show");
    clearTimeout(toast._t); toast._t = setTimeout(function () { toastEl.classList.remove("show"); }, 1600);
  }

  document.addEventListener("DOMContentLoaded", function () {
    setLang(root.dataset.lang);
    setTheme(store("theme") || "auto");

    var lb = document.getElementById("lang-btn");
    if (lb) lb.addEventListener("click", function () {
      var l = root.dataset.lang === "de" ? "en" : "de"; store("lang", l); setLang(l);
    });
    var tb = document.getElementById("theme-btn");
    if (tb) tb.addEventListener("click", function () {
      var cur = store("theme") || "auto", next = THEMES[(THEMES.indexOf(cur) + 1) % THEMES.length];
      store("theme", next); setTheme(next);
    });
    var dn = document.querySelector(".docs-nav details");
    if (dn && window.matchMedia && window.matchMedia("(max-width: 900px)").matches) dn.removeAttribute("open");

    var mb = document.getElementById("menu-btn"), nav = document.querySelector(".nav");
    if (mb && nav) mb.addEventListener("click", function () {
      var open = nav.classList.toggle("open"); mb.setAttribute("aria-expanded", open ? "true" : "false");
    });

    document.querySelectorAll("[data-copy]").forEach(function (b) {
      b.addEventListener("click", function () {
        var text = b.getAttribute("data-copy");
        var done = function () { toast(PhosSite.t("copied") + ": " + text); };
        if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(done, done);
        else {
          var ta = document.createElement("textarea"); ta.value = text; document.body.appendChild(ta); ta.select();
          try { document.execCommand("copy"); } catch (e) { /* ignore */ }
          ta.remove(); done();
        }
      });
    });

    /* galleries: buttons with data-shot switch the image in the same .gallery */
    document.querySelectorAll(".gallery").forEach(function (g) {
      var img = g.querySelector("figure img"), cap = g.querySelectorAll("figcaption [data-cap]");
      g.querySelectorAll(".gallery-tabs button").forEach(function (b, i, all) {
        b.addEventListener("click", function () {
          all.forEach(function (x) { x.setAttribute("aria-selected", x === b ? "true" : "false"); });
          img.src = b.getAttribute("data-shot");
          img.alt = b.textContent.trim();
          cap.forEach(function (c) { c.hidden = c.getAttribute("data-cap") !== String(i); });
        });
      });
    });

    /* cover wall + live counts on the start page */
    var wall = document.getElementById("cover-wall");
    var counts = document.querySelectorAll("[data-count]");
    if (wall || counts.length) {
      fetch("data/modules.json").then(function (r) { return r.json(); }).then(function (data) {
        var mods = data.modules, authors = {}, kinds = {};
        mods.forEach(function (m) { if (m.author) authors[m.author] = 1; kinds[m.kind] = (kinds[m.kind] || 0) + 1; });
        var c = { modules: data.published || mods.length, authors: Object.keys(authors).length, covers: 0,
          reference: (kinds.bible || 0) + (kinds.commentary || 0) + (kinds.dictionary || 0) + (kinds.map || 0) + (kinds.readingplan || 0) };
        var withCover = mods.filter(function (m) { return m.cover; });
        c.covers = withCover.length;
        counts.forEach(function (el) {
          var v = c[el.getAttribute("data-count")];
          if (v !== undefined) el.textContent = v.toLocaleString(root.dataset.lang === "de" ? "de-DE" : "en-US");
        });
        if (wall) {
          for (var i = withCover.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = withCover[i]; withCover[i] = withCover[j]; withCover[j] = t; }
          var pick = withCover.slice(0, 28), track = document.createElement("div");
          track.className = "track";
          pick.concat(pick).forEach(function (m, k) {
            var a = document.createElement("a");
            a.href = "modules.html#" + encodeURIComponent(m.id);
            a.title = m.title;
            if (k >= pick.length) { a.setAttribute("aria-hidden", "true"); a.tabIndex = -1; }
            var im = document.createElement("img");
            im.src = m.cover; im.alt = k >= pick.length ? "" : m.title; im.loading = "lazy"; im.width = 110; im.height = 160;
            a.appendChild(im); track.appendChild(a);
          });
          wall.appendChild(track);
        }
      }).catch(function () { if (wall) wall.hidden = true; });
    }
  });
})();
