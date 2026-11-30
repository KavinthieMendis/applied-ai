/* Applied AI study hub — shared behaviour for every page.
   - Builds the top bar, contents sidebar and prev/next pager around <main>.
   - Light/dark theme toggle remembered in localStorage.
   - Quick-check MCQs (.mcq) and tutorial Q&A cards (.qa) whose answers stay
     hidden until you have written an attempt.
   - Small helpers (AAI.*) used by the page-specific "Try it" widgets.
   No external libraries or network calls: pages work when opened from disk. */
(function () {
  "use strict";

  // ---------- theme (runs immediately to avoid a flash) ----------
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  var saved = store("aai-theme");
  var prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  var forced = (/[?&]theme=(light|dark)/.exec(location.search) || [])[1]; // used by the screenshot checker
  document.documentElement.setAttribute("data-theme", forced || saved || (prefersDark ? "dark" : "light"));

  var WEEKS = [
    { n: 1, title: "Introduction to AI", dir: "week-01" },
    { n: 2, title: "Search", dir: "week-02" },
    { n: 3, title: "Adversarial Games", dir: "week-03" },
    { n: 4, title: "Agents & Environments", dir: "week-04" },
    { n: 5, title: "Knowledge Representation", dir: "week-05" },
    { n: 7, title: "Machine Learning", dir: "week-07" },
    { n: 8, title: "Neural Networks", dir: "week-08" },
    { n: 9, title: "Deep Learning & Vision", dir: "week-09" },
    { n: 10, title: "LLMs & Generative AI", dir: "week-10" },
    { n: 11, title: "Reinforcement Learning", dir: "week-11" }
  ];

  // ---------- helpers exposed to widgets ----------
  var SVGNS = "http://www.w3.org/2000/svg";
  var AAI = {
    WEEKS: WEEKS,
    store: store,
    $: function (s, r) { return (r || document).querySelector(s); },
    $$: function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); },
    el: function (tag, attrs, kids) {
      var e = document.createElement(tag);
      for (var k in attrs || {}) {
        if (k === "text") e.textContent = attrs[k];
        else if (k === "html") e.innerHTML = attrs[k];
        else if (k.slice(0, 2) === "on") e.addEventListener(k.slice(2), attrs[k]);
        else e.setAttribute(k, attrs[k]);
      }
      (kids || []).forEach(function (c) { e.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
      return e;
    },
    svg: function (tag, attrs, parent) {
      var e = document.createElementNS(SVGNS, tag);
      for (var k in attrs || {}) {
        if (k === "text") e.textContent = attrs[k];
        else if (k.slice(0, 2) === "on") e.addEventListener(k.slice(2), attrs[k]);
        else e.setAttribute(k, attrs[k]);
      }
      if (parent) parent.appendChild(e);
      return e;
    },
    clear: function (node) { while (node.firstChild) node.removeChild(node.firstChild); return node; },
    // seeded random (mulberry32) so every reader sees the same "random" example
    rng: function (seed) {
      var a = seed >>> 0;
      return function () { a |= 0; a = (a + 0x6D2B79F5) | 0; var t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    },
    scale: function (d0, d1, r0, r1) { return function (v) { return r0 + (v - d0) * (r1 - r0) / (d1 - d0); }; },
    fmt: function (v, d) { if (!isFinite(v)) return v > 0 ? "∞" : "−∞"; var s = Number(v).toFixed(d === undefined ? 2 : d); return s.replace("-", "−"); },
    live: function (widget, html) { var p = widget.querySelector(".w-live"); if (p) p.innerHTML = html; },
    // simple axes for a chart area; returns {x, y} scales
    axes: function (g, o) {
      var x = AAI.scale(o.x0, o.x1, o.left, o.width - o.right);
      var y = AAI.scale(o.y0, o.y1, o.height - o.bottom, o.top);
      (o.xticks || []).forEach(function (t) {
        AAI.svg("line", { x1: x(t), x2: x(t), y1: o.top, y2: o.height - o.bottom, class: "grid" }, g);
        AAI.svg("text", { x: x(t), y: o.height - o.bottom + 16, "text-anchor": "middle", text: t }, g);
      });
      (o.yticks || []).forEach(function (t) {
        AAI.svg("line", { x1: o.left, x2: o.width - o.right, y1: y(t), y2: y(t), class: "grid" }, g);
        AAI.svg("text", { x: o.left - 6, y: y(t) + 4, "text-anchor": "end", text: t }, g);
      });
      AAI.svg("line", { x1: o.left, x2: o.width - o.right, y1: o.height - o.bottom, y2: o.height - o.bottom, class: "axis" }, g);
      AAI.svg("line", { x1: o.left, x2: o.left, y1: o.top, y2: o.height - o.bottom, class: "axis" }, g);
      if (o.xlabel) AAI.svg("text", { x: (o.left + o.width - o.right) / 2, y: o.height - 4, "text-anchor": "middle", text: o.xlabel }, g);
      if (o.ylabel) AAI.svg("text", { x: 12, y: (o.top + o.height - o.bottom) / 2, "text-anchor": "middle", transform: "rotate(-90 12 " + (o.top + o.height - o.bottom) / 2 + ")", text: o.ylabel }, g);
      return { x: x, y: y };
    },
    ready: function (fn) { if (document.readyState !== "loading") fn(); else document.addEventListener("DOMContentLoaded", fn); }
  };
  window.AAI = AAI;

  function slug(t) { return t.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 50); }

  // ---------- page chrome ----------
  function buildChrome() {
    var body = document.body;
    var main = AAI.$("main.content");
    if (!main) return;
    var week = parseInt(body.getAttribute("data-week"), 10);
    var kind = body.getAttribute("data-kind"); // explained | tutorial
    var inWeek = !isNaN(week);
    var inExam = body.getAttribute("data-section") === "exam";
    var root = inWeek || inExam ? "../" : "";

    var nav = AAI.el("nav", { "aria-label": "Page navigation" });
    if (inWeek) {
      var w = WEEKS.filter(function (x) { return x.n === week; })[0];
      nav.appendChild(AAI.el("a", { href: "explained.html", "aria-current": kind === "explained" ? "page" : "false", text: "Week " + week + " · Explained simply" }));
      nav.appendChild(AAI.el("a", { href: "tutorial.html", "aria-current": kind === "tutorial" ? "page" : "false", text: "Tutorial Q&A" }));
    }
    if (inExam) {
      [["index.html", "Exam prep"], ["ict-2021.html", "ICT 2021"], ["mock-2022.html", "Mock 2022"], ["mock-ict-2.html", "Mock ICT 2"], ["ict-2025-questions.html", "ICT 2025 set"]].forEach(function (l) {
        var here = location.pathname.split("/").pop() === l[0];
        nav.appendChild(AAI.el("a", { href: l[0], "aria-current": here ? "page" : "false", text: l[1] }));
      });
    }
    var themeBtn = AAI.el("button", { class: "iconbtn", id: "themeBtn", type: "button", "aria-label": "Toggle light or dark theme" });
    function paintThemeBtn() { themeBtn.textContent = document.documentElement.getAttribute("data-theme") === "dark" ? "☀️ Light" : "🌙 Dark"; }
    paintThemeBtn();
    themeBtn.addEventListener("click", function () {
      var t = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", t); store("aai-theme", t); paintThemeBtn();
      document.dispatchEvent(new Event("aai-theme"));
    });
    var menuBtn = AAI.el("button", { class: "iconbtn", id: "menuBtn", type: "button", "aria-expanded": "false", "aria-controls": "toc", text: "☰ Contents" });
    var bar = AAI.el("header", { class: "topbar" }, [AAI.el("a", { class: "brand", href: root + "index.html", text: "🧠 Applied AI hub" }), nav, menuBtn, themeBtn]);

    var toc = AAI.el("aside", { class: "toc", id: "toc", "aria-label": "Contents" });
    var heads = AAI.$$("h2", main);
    if (heads.length) {
      toc.appendChild(AAI.el("p", { text: "On this page" }));
      var ol = AAI.el("ol");
      heads.forEach(function (h) {
        if (!h.id) h.id = slug(h.textContent);
        var a = AAI.el("a", { href: "#" + h.id, text: h.textContent.replace(/^\d+\.\s*/, function (m) { return m; }) });
        a.addEventListener("click", function () { toc.classList.remove("open"); menuBtn.setAttribute("aria-expanded", "false"); });
        ol.appendChild(AAI.el("li", {}, [a]));
      });
      toc.appendChild(ol);
      if ("IntersectionObserver" in window) {
        var links = AAI.$$("a", toc);
        var io = new IntersectionObserver(function (es) {
          es.forEach(function (e) {
            if (e.isIntersecting) links.forEach(function (l) { l.classList.toggle("active", l.getAttribute("href") === "#" + e.target.id); });
          });
        }, { rootMargin: "-60px 0px -70% 0px" });
        heads.forEach(function (h) { io.observe(h); });
      }
    }
    menuBtn.addEventListener("click", function () {
      var o = toc.classList.toggle("open"); menuBtn.setAttribute("aria-expanded", o ? "true" : "false");
    });

    var layout = AAI.el("div", { class: "layout" });
    main.parentNode.insertBefore(layout, main);
    layout.appendChild(toc); layout.appendChild(main);
    body.insertBefore(bar, body.firstChild);

    // pager across all pages in order
    if (inWeek) {
      var seq = [];
      WEEKS.forEach(function (x) { seq.push({ href: "../" + x.dir + "/explained.html", label: "Week " + x.n + " · Explained", n: x.n, k: "explained" }); seq.push({ href: "../" + x.dir + "/tutorial.html", label: "Week " + x.n + " · Tutorial", n: x.n, k: "tutorial" }); });
      var i = seq.findIndex(function (s) { return s.n === week && s.k === kind; });
      var pager = AAI.el("div", { class: "pager" });
      pager.appendChild(i > 0 ? AAI.el("a", { href: seq[i - 1].href, text: "← " + seq[i - 1].label }) : AAI.el("span"));
      pager.appendChild(AAI.el("a", { href: "../index.html", text: "All weeks" }));
      pager.appendChild(i < seq.length - 1 ? AAI.el("a", { href: seq[i + 1].href, text: seq[i + 1].label + " →" }) : AAI.el("span"));
      main.appendChild(pager);
    }
  }

  // ---------- quick-check MCQs ----------
  function buildMCQs() {
    AAI.$$(".mcq").forEach(function (m) {
      var ans = parseInt(m.getAttribute("data-answer"), 10);
      AAI.$$("li", m).forEach(function (li, idx) {
        var b = AAI.el("button", { type: "button", html: li.innerHTML });
        li.innerHTML = ""; li.appendChild(b);
        b.addEventListener("click", function () {
          if (idx === ans) { b.classList.add("right"); m.classList.add("done"); b.setAttribute("aria-label", "Correct: " + b.textContent); }
          else { b.classList.add("wrong"); b.setAttribute("aria-label", "Not this one: " + b.textContent); }
        });
      });
    });
  }

  // ---------- tutorial Q&A ----------
  function buildQA() {
    var cards = AAI.$$(".qa");
    if (!cards.length) return;
    var week = document.body.getAttribute("data-week");
    var sid = document.body.getAttribute("data-store") || ("w" + week);   // exam pages set data-store
    var key = function (id) { return "aai-qa-" + sid + "-" + id; };
    var MIN = 15;

    var prog = AAI.el("div", { class: "progress", "aria-live": "polite" });
    var bar = AAI.el("div", { class: "bar" }, [AAI.el("i")]);
    var txt = AAI.el("div", { class: "txt" });
    var reset = AAI.el("button", { class: "iconbtn", type: "button", text: "Reset my answers on this page" });
    prog.appendChild(bar); prog.appendChild(txt);
    var first = cards[0];
    first.parentNode.insertBefore(prog, AAI.$(".qa-intro-end") || first);

    function update() {
      var rev = 0, got = 0;
      cards.forEach(function (c) { if (c.classList.contains("revealed")) rev++; if (c.classList.contains("status-got")) got++; });
      bar.firstChild.style.width = (100 * rev / cards.length) + "%";
      AAI.clear(txt);
      txt.appendChild(AAI.el("span", { text: rev + " of " + cards.length + " answers unlocked · " + got + " marked “Got it”" }));
      txt.appendChild(reset);
      store("aai-progress-" + sid, JSON.stringify({ revealed: rev, total: cards.length, got: got }));
    }
    reset.addEventListener("click", function () {
      if (!confirm("Clear every attempt and mark on this page?")) return;
      cards.forEach(function (c) { try { localStorage.removeItem(key(c.id)); } catch (e) {} });
      location.reload();
    });

    cards.forEach(function (c, i) {
      if (!c.id) c.id = "q" + (i + 1);
      var ans = AAI.$(".qa-a", c);
      var hint = AAI.$(".qa-hint", c);
      if (hint) hint.hidden = true;
      if (ans) ans.hidden = true;
      var state = {};
      try { state = JSON.parse(store(key(c.id)) || "{}") || {}; } catch (e) { state = {}; }

      var ta = AAI.el("textarea", { "aria-label": "Your answer to " + (AAI.$("h3", c) || {}).textContent, placeholder: "Write your answer here first (or tick the box if you worked it out on paper / in the notebook). Your attempt is saved in this browser." });
      ta.value = state.attempt || "";
      var paper = AAI.el("input", { type: "checkbox" });
      paper.checked = !!state.paper;
      var paperLbl = AAI.el("label", {}, [paper, " I answered on paper / in the notebook"]);
      var count = AAI.el("span", { class: "count" });
      var btn = AAI.el("button", { class: "btn", type: "button", text: "Reveal model answer" });
      var hintBtn = hint ? AAI.el("button", { class: "btn ghost", type: "button", text: "Show a hint" }) : null;
      var row = AAI.el("div", { class: "qa-bar" }, [btn].concat(hintBtn ? [hintBtn] : []).concat([paperLbl, count]));
      var mark = AAI.el("div", { class: "mark" }, [AAI.el("span", { text: "How did you do?" })]);
      var marks = { got: "✅ Got it", partly: "🟡 Partly", review: "🔁 Review again" };
      Object.keys(marks).forEach(function (k) {
        var b = AAI.el("button", { type: "button", text: marks[k], "data-k": k });
        b.addEventListener("click", function () { state.mark = k; save(); paint(); });
        mark.appendChild(b);
      });
      var hideBtn = AAI.el("button", { type: "button", text: "Hide answer (test me again)" });
      hideBtn.addEventListener("click", function () { state.revealed = false; save(); paint(); });
      mark.appendChild(hideBtn);

      // multiple-choice cards: <ol class="qa-opts" data-answer="i">. Picking an option is the attempt.
      var opts = AAI.$("ol.qa-opts", c), optBtns = [];
      if (opts) {
        c.optRight = parseInt(opts.getAttribute("data-answer"), 10);
        AAI.$$("li", opts).forEach(function (li, k) {
          var b = AAI.el("button", { type: "button", html: String.fromCharCode(65 + k) + ". " + li.innerHTML });
          li.innerHTML = ""; li.appendChild(b); optBtns.push(b);
          b.addEventListener("click", function () { if (state.revealed) return; state.choice = k; save(); paint(); });
        });
        ta.hidden = true; paperLbl.hidden = true;
      }

      var anchor = ans || null;
      c.insertBefore(ta, anchor); c.insertBefore(row, anchor); if (hint) c.insertBefore(hint, anchor);
      c.appendChild(mark);

      function ok() { return opts ? typeof state.choice === "number" : (ta.value.trim().length >= MIN || paper.checked); }
      function save() { state.attempt = ta.value; state.paper = paper.checked; store(key(c.id), JSON.stringify(state)); }
      function paint() {
        var n = ta.value.trim().length;
        btn.disabled = !ok() || state.revealed;
        if (opts) {
          count.textContent = state.revealed ? (state.choice === c.optRight ? "✓ Your choice matches." : "✗ You chose " + String.fromCharCode(65 + state.choice) + ".") : (ok() ? "Ready — check yourself." : "Pick an option to unlock");
          optBtns.forEach(function (b, k) {
            b.classList.toggle("chosen", k === state.choice);
            b.classList.toggle("right", !!state.revealed && k === c.optRight);
            b.classList.toggle("wrong", !!state.revealed && k === state.choice && k !== c.optRight);
            b.setAttribute("aria-pressed", k === state.choice ? "true" : "false");
          });
        } else
        count.textContent = state.revealed ? "" : (ok() ? "Ready — check yourself." : "Write at least " + MIN + " characters to unlock (" + n + "/" + MIN + ")");
        if (ans) ans.hidden = !state.revealed;
        c.classList.toggle("revealed", !!state.revealed);
        c.classList.toggle("status-got", !!(state.revealed && state.mark === "got"));
        c.classList.toggle("status-review", !!(state.revealed && state.mark === "review"));
        AAI.$$(".mark button[data-k]", c).forEach(function (b) { b.classList.toggle("sel", b.getAttribute("data-k") === state.mark); });
        update();
      }
      ta.addEventListener("input", function () { save(); paint(); });
      paper.addEventListener("change", function () { save(); paint(); });
      btn.addEventListener("click", function () { if (!ok()) return; state.revealed = true; save(); paint(); if (ans) ans.focus && ans.setAttribute("tabindex", "-1"); });
      if (hintBtn) hintBtn.addEventListener("click", function () { hint.hidden = !hint.hidden; hintBtn.textContent = hint.hidden ? "Show a hint" : "Hide hint"; });
      paint();
    });
    update();
  }

  // ---------- error capture + self-test (used by the headless checker) ----------
  var errors = [];
  window.addEventListener("error", function (e) {
    errors.push((e.message || "error") + " @" + (e.lineno || "?"));
    document.documentElement.setAttribute("data-js-errors", errors.join(" | "));
  });
  function selfTest() {
    if (!/[?&]selftest/.test(location.search)) return;
    var n = 0;
    try {
      AAI.$$(".widget input, .widget select").forEach(function (inp) {
        var vals = inp.type === "range" || inp.type === "number" ? [inp.min || 0, inp.max || 10, inp.value] :
          inp.tagName === "SELECT" ? Array.prototype.map.call(inp.options, function (o) { return o.value; }) :
          inp.type === "checkbox" ? [true, false] : [inp.value];
        vals.forEach(function (v) {
          if (inp.type === "checkbox") inp.checked = v; else inp.value = v;
          inp.dispatchEvent(new Event("input", { bubbles: true }));
          inp.dispatchEvent(new Event("change", { bubbles: true })); n++;
        });
      });
      for (var round = 0; round < 3; round++) {
        AAI.$$(".widget button, .widget svg [data-click]").forEach(function (b) {
          if (b.disabled) return;
          b.dispatchEvent(new MouseEvent("click", { bubbles: true })); n++;
        });
      }
      AAI.$$(".mcq button").forEach(function (b) { b.click(); n++; });
      AAI.$$(".qa").forEach(function (c) {
        var ta = AAI.$("textarea", c); ta.value = "self-test attempt long enough"; ta.dispatchEvent(new Event("input"));
        var ob = AAI.$("ol.qa-opts button", c); if (ob) ob.click();
        AAI.$$(".qa-bar .btn", c).forEach(function (b) { b.click(); });
        var a = AAI.$(".qa-a", c);
        if (a && a.hidden) errors.push("qa " + c.id + " did not reveal");
        var g = AAI.$(".mark button[data-k='got']", c); if (g) g.click();
        n++;
      });
    } catch (e) { errors.push("selftest: " + e.message); }
    // report anything sticking out past the viewport (sideways scrolling on phones)
    var cw = document.documentElement.clientWidth, wide = [];
    AAI.$$("main *").forEach(function (el) {
      if (el.closest(".tablewrap, pre")) return;
      if (el.getBoundingClientRect().right > cw + 1) wide.push(el.tagName.toLowerCase() + (el.id ? "#" + el.id : ""));
    });
    if (wide.length) document.documentElement.setAttribute("data-overflow", wide.slice(0, 6).join(", "));
    document.documentElement.setAttribute("data-selftest", "ran " + n + " interactions; errors=" + errors.length + "; width " + document.documentElement.clientWidth + "/" + document.documentElement.scrollWidth);
    if (errors.length) document.documentElement.setAttribute("data-js-errors", errors.join(" | "));
  }

  AAI.ready(function () {
    try { buildChrome(); buildMCQs(); buildQA(); }
    catch (e) { errors.push("chrome: " + e.message); document.documentElement.setAttribute("data-js-errors", errors.join(" | ")); }
    setTimeout(selfTest, 50);
  });
})();
