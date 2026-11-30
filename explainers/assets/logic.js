/* Tiny propositional-logic engine for the week-5 explainer.
   parse(text) → AST; truth tables; step-by-step CNF conversion; resolution.
   Syntax accepted: letters/words as symbols; ¬ ~ ! not; ∧ & and; ∨ | or;
   ⇒ -> => implies; ⇔ <-> <=> iff; parentheses; True / False. */
(function (root) {
  "use strict";
  function tokenize(s) {
    var out = [], i = 0, m;
    var ops = [["<->", "iff"], ["<=>", "iff"], ["⇔", "iff"], ["↔", "iff"], ["->", "imp"], ["=>", "imp"], ["⇒", "imp"], ["→", "imp"], ["¬", "not"], ["~", "not"], ["!", "not"], ["￢", "not"], ["∧", "and"], ["&", "and"], ["^", "and"], ["∨", "or"], ["|", "or"], ["v ", null], ["(", "("], [")", ")"]];
    while (i < s.length) {
      if (/\s/.test(s[i])) { i++; continue; }
      var hit = null;
      for (var k = 0; k < ops.length; k++) if (ops[k][1] && s.substr(i, ops[k][0].length) === ops[k][0]) { hit = ops[k]; break; }
      if (hit) { out.push({ t: hit[1] }); i += hit[0].length; continue; }
      if ((m = /^[A-Za-z_][A-Za-z0-9_]*/.exec(s.slice(i)))) {
        var w = m[0], lw = w.toLowerCase();
        if (lw === "and") out.push({ t: "and" }); else if (lw === "or") out.push({ t: "or" }); else if (lw === "not") out.push({ t: "not" });
        else if (lw === "implies") out.push({ t: "imp" }); else if (lw === "iff") out.push({ t: "iff" });
        else if (lw === "true") out.push({ t: "const", v: true }); else if (lw === "false") out.push({ t: "const", v: false });
        else out.push({ t: "var", n: w });
        i += w.length; continue;
      }
      throw new Error("Unexpected character '" + s[i] + "'");
    }
    return out;
  }
  function parse(s) {
    var toks = tokenize(s), p = 0;
    function peek() { return toks[p] ? toks[p].t : null; }
    function iff() { var a = imp(); while (peek() === "iff") { p++; a = { t: "iff", a: a, b: imp() }; } return a; }
    function imp() { var a = or(); if (peek() === "imp") { p++; return { t: "imp", a: a, b: imp() }; } return a; }
    function or() { var a = and(); while (peek() === "or") { p++; a = { t: "or", a: a, b: and() }; } return a; }
    function and() { var a = not(); while (peek() === "and") { p++; a = { t: "and", a: a, b: not() }; } return a; }
    function not() { if (peek() === "not") { p++; return { t: "not", a: not() }; } return atom(); }
    function atom() {
      var tk = toks[p];
      if (!tk) throw new Error("Formula ended too early");
      if (tk.t === "(") { p++; var e = iff(); if (peek() !== ")") throw new Error("Missing ')'"); p++; return e; }
      if (tk.t === "var" || tk.t === "const") { p++; return tk; }
      throw new Error("Unexpected '" + tk.t + "'");
    }
    var r = iff(); if (p < toks.length) throw new Error("Unexpected extra input"); return r;
  }
  var PREC = { iff: 1, imp: 2, or: 3, and: 4, not: 5, var: 6, const: 6 };
  var SYM = { iff: " ⇔ ", imp: " ⇒ ", or: " ∨ ", and: " ∧ " };
  function show(e, parent) {
    var s;
    if (e.t === "var") s = e.n;
    else if (e.t === "const") s = e.v ? "True" : "False";
    else if (e.t === "not") s = "¬" + show(e.a, "not");
    else s = show(e.a, e.t) + SYM[e.t] + show(e.b, e.t);
    var binary = { and: 1, or: 1, imp: 1, iff: 1 };
    // bracket every binary sub-formula under a different operator (clearer than relying on precedence)
    if (parent && binary[e.t] && (parent === "not" || parent !== e.t || e.t === "imp" || e.t === "iff")) s = "(" + s + ")";
    return s;
  }
  function vars(e, acc) {
    acc = acc || [];
    if (e.t === "var") { if (acc.indexOf(e.n) < 0) acc.push(e.n); }
    else if (e.a) { vars(e.a, acc); if (e.b) vars(e.b, acc); }
    return acc;
  }
  function evalE(e, m) {
    switch (e.t) {
      case "var": return !!m[e.n];
      case "const": return e.v;
      case "not": return !evalE(e.a, m);
      case "and": return evalE(e.a, m) && evalE(e.b, m);
      case "or": return evalE(e.a, m) || evalE(e.b, m);
      case "imp": return !evalE(e.a, m) || evalE(e.b, m);
      case "iff": return evalE(e.a, m) === evalE(e.b, m);
    }
  }
  function models(vs) {
    var out = [];
    for (var i = 0; i < Math.pow(2, vs.length); i++) { var m = {}; vs.forEach(function (v, k) { m[v] = !!(i & (1 << (vs.length - 1 - k))); }); out.push(m); }
    return out;
  }
  // ---- CNF, step by step ----
  function elimIff(e) {
    if (e.t === "iff") { var a = elimIff(e.a), b = elimIff(e.b); return { t: "and", a: { t: "imp", a: a, b: b }, b: { t: "imp", a: b, b: a } }; }
    if (e.t === "var" || e.t === "const") return e;
    if (e.t === "not") return { t: "not", a: elimIff(e.a) };
    return { t: e.t, a: elimIff(e.a), b: elimIff(e.b) };
  }
  function elimImp(e) {
    if (e.t === "imp") return { t: "or", a: { t: "not", a: elimImp(e.a) }, b: elimImp(e.b) };
    if (e.t === "var" || e.t === "const") return e;
    if (e.t === "not") return { t: "not", a: elimImp(e.a) };
    return { t: e.t, a: elimImp(e.a), b: elimImp(e.b) };
  }
  function nnf(e) {
    if (e.t === "not") {
      var x = e.a;
      if (x.t === "not") return nnf(x.a);
      if (x.t === "and") return { t: "or", a: nnf({ t: "not", a: x.a }), b: nnf({ t: "not", a: x.b }) };
      if (x.t === "or") return { t: "and", a: nnf({ t: "not", a: x.a }), b: nnf({ t: "not", a: x.b }) };
      if (x.t === "const") return { t: "const", v: !x.v };
      return e;
    }
    if (e.t === "and" || e.t === "or") return { t: e.t, a: nnf(e.a), b: nnf(e.b) };
    return e;
  }
  function dist(e) {
    if (e.t === "and") return { t: "and", a: dist(e.a), b: dist(e.b) };
    if (e.t === "or") {
      var a = dist(e.a), b = dist(e.b);
      if (a.t === "and") return dist({ t: "and", a: { t: "or", a: a.a, b: b }, b: { t: "or", a: a.b, b: b } });
      if (b.t === "and") return dist({ t: "and", a: { t: "or", a: a, b: b.a }, b: { t: "or", a: a, b: b.b } });
      return { t: "or", a: a, b: b };
    }
    return e;
  }
  function lit(e) { return e.t === "not" ? "¬" + e.a.n : e.n; }
  function clauses(e) {
    var conj = [];
    (function c(x) { if (x.t === "and") { c(x.a); c(x.b); } else conj.push(x); })(e);
    var out = [], seen = {};
    conj.forEach(function (d) {
      var ls = [], taut = false, hasTrue = false;
      (function g(x) { if (x.t === "or") { g(x.a); g(x.b); } else if (x.t === "const") { if (x.v) hasTrue = true; } else ls.push(lit(x)); })(d);
      if (hasTrue) return;
      ls = ls.filter(function (l, i) { return ls.indexOf(l) === i; }).sort(function (p, q) { return p.replace("¬", "") < q.replace("¬", "") ? -1 : p.replace("¬", "") > q.replace("¬", "") ? 1 : p.length - q.length; });
      ls.forEach(function (l) { if (l[0] !== "¬" && ls.indexOf("¬" + l) >= 0) taut = true; });
      var k = ls.join("|");
      if (!taut && !seen[k]) { seen[k] = 1; out.push(ls); }
    });
    return out;
  }
  function cnfSteps(e) {
    var s1 = elimIff(e), s2 = elimImp(s1), s3 = nnf(s2), s4 = dist(s3);
    return [
      ["Start", show(e)],
      ["1. Eliminate ⇔: α ⇔ β becomes (α ⇒ β) ∧ (β ⇒ α)", show(s1)],
      ["2. Eliminate ⇒: α ⇒ β becomes ¬α ∨ β", show(s2)],
      ["3. Move ¬ inwards (De Morgan, double negation)", show(s3)],
      ["4. Distribute ∨ over ∧ and flatten", show(s4)]
    ].concat([["Clauses (tautologies and duplicates removed)", clauses(s4).map(function (c) { return "{" + (c.length ? c.join(", ") : "") + "}"; }).join("  ") || "(none: the formula is valid)"]]);
  }
  function cnfClauses(e) { return clauses(dist(nnf(elimImp(elimIff(e))))); }
  // ---- resolution (saturation, with proof extraction) ----
  function neg(l) { return l[0] === "¬" ? l.slice(1) : "¬" + l; }
  function key(c) { return c.slice().sort().join("|"); }
  function resolve(start, maxNew) {
    var list = start.map(function (c, i) { return { c: c, from: null, id: i + 1 }; }), seen = {};
    list.forEach(function (x) { seen[key(x.c)] = 1; });
    maxNew = maxNew || 400;
    var i = 0;
    while (i < list.length) {
      for (var j = 0; j < i; j++) {
        var A = list[i].c, B = list[j].c;
        for (var a = 0; a < A.length; a++) {
          if (B.indexOf(neg(A[a])) < 0) continue;
          var r = A.filter(function (l) { return l !== A[a]; }).concat(B.filter(function (l) { return l !== neg(A[a]); }));
          r = r.filter(function (l, k) { return r.indexOf(l) === k; });
          if (r.some(function (l) { return r.indexOf(neg(l)) >= 0; })) continue;
          var k2 = key(r);
          if (seen[k2]) continue;
          seen[k2] = 1;
          var node = { c: r, from: [list[j].id, list[i].id], on: A[a].replace("¬", ""), id: list.length + 1 };
          list.push(node);
          if (!r.length) return { proved: true, list: list, proof: extract(list, node) };
          if (list.length - start.length > maxNew) return { proved: false, gaveUp: true, list: list };
        }
      }
      i++;
    }
    return { proved: false, list: list };
  }
  function extract(list, node) {
    var need = {}, byId = {};
    list.forEach(function (x) { byId[x.id] = x; });
    (function walk(n) { if (need[n.id]) return; need[n.id] = 1; if (n.from) n.from.forEach(function (f) { walk(byId[f]); }); })(node);
    return list.filter(function (x) { return need[x.id]; });
  }
  function showClause(c) { return c.length ? c.join(" ∨ ") : "□ (empty clause: contradiction)"; }
  root.Logic = { parse: parse, show: show, vars: vars, evalE: evalE, models: models, cnfSteps: cnfSteps, cnfClauses: cnfClauses, resolve: resolve, showClause: showClause, neg: neg };
})(typeof window !== "undefined" ? window : globalThis);
