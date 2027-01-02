// The kit's animation core. No libraries: every value on screen is a pure function of film time,
// so frames can be drawn in any order and each render is identical. MIT, see LICENSE.
"use strict";
window.Kit = (() => {
  const D = window.DATA, W = D.width, H = D.height, tall = H > W, C = D.theme;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const EASE = {
    linear: k => k, out: k => 1 - (1 - k) ** 3, expo: k => k >= 1 ? 1 : 1 - 2 ** (-10 * k), io: k => k < .5 ? 4 * k ** 3 : 1 - (2 - 2 * k) ** 3 / 2,
    back: k => 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2, step: k => k >= 1 ? 1 : k <= 0 ? 0 : [.0, .7, .2, 1][Math.floor(k * 4)],
  };
  const seg = (t, at, dur, ease = "out") => EASE[ease](clamp((t - at) / dur)); // 0 before `at`, 1 after `at + dur`
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }; // use instead of Math.random()
  const el = (parent, tag, cls = "", text) => { const n = document.createElement(tag); n.className = cls; if (text !== undefined) n.textContent = text; parent.appendChild(n); return n; };
  const svg = (parent, tag, attrs = {}, text) => { const n = document.createElementNS("http://www.w3.org/2000/svg", tag); for (const k in attrs) n.setAttribute(k, attrs[k]); if (text !== undefined) n.textContent = text; parent.appendChild(n); return n; };
  const decimals = v => (String(v).split(".")[1] || "").length;
  const fmt = (v, like = v) => { // 1,350,000 -> 1.35M, but only when nothing is lost. In a chart, `like` is all its values, so they share one form
    const all = [like].flat(), most = unit => Math.max(...all.map(x => decimals(x / unit)));
    for (const [size, unit, mark] of [[1e12, 1e12, "T"], [1e9, 1e9, "B"], [1e6, 1e6, "M"], [1e4, 1e3, "k"]])
      if (all.every(x => Math.abs(x) >= size && Math.abs(x) < unit * 1e3 && Math.abs(x / unit * 100 - Math.round(x / unit * 100)) < 1e-6)) return (v / unit).toFixed(most(unit)) + mark;
    return Number(v).toLocaleString("en-GB", { minimumFractionDigits: most(1), maximumFractionDigits: most(1) });
  }; // end fmt

  /* How each style moves. `enter` is where an item comes from: x, y, z (px), s (scale), r (degrees), o (opacity), wipe. */
  const LOOKS = {
    corporate: { enter: { y: 46, o: 0, dur: .6, ease: "out" }, head: { y: 26, o: 0, dur: .6 }, cut: "slide", cutDur: .6 },
    boardroom: { enter: { o: 0, dur: 1.2, ease: "io" }, head: { o: 0, dur: 1.3, ease: "io" }, cut: "dip", cutDur: 1, flat: true },
    newsroom: { enter: { wipe: 1, dur: .45, ease: "expo" }, head: { wipe: 1, dur: .5, ease: "expo" }, cut: "bar", cutDur: .7, flat: true },
    whiteboard: { enter: { wipe: 1, r: -2, dur: .7, ease: "io" }, head: { wipe: 1, dur: .9, ease: "io" }, cut: "scroll", cutDur: .9 },
    playful: { enter: { s: .2, r: -14, o: 0, dur: .5, ease: "back" }, head: { s: .6, o: 0, dur: .5, ease: "back" }, cut: "iris", cutDur: .6, stroke: C.ink },
    future: { enter: { z: -900, y: 60, o: 0, dur: .9, ease: "expo" }, head: { z: -500, o: 0, dur: 1, ease: "expo" }, cut: "zoom", cutDur: .8 },
    incident: { enter: { o: 0, dur: .28, ease: "step" }, head: { o: 0, dur: .3, ease: "step" }, cut: "glitch", cutDur: .4, flat: true },
  };
  const look = LOOKS[D.styleName], types = {}, problems = [], scenes = [];

  /* ---------- movement ---------- */
  const moves = new Map();
  const enter = (node, at, m = {}) => { if (!moves.has(node)) moves.set(node, []); moves.get(node).push({ ease: "out", dur: .6, ...look.enter, ...m, at, way: 1 }); return node; };
  const leave = (node, at, m = {}) => { if (!moves.has(node)) moves.set(node, []); moves.get(node).push({ ease: "io", dur: .4, o: 0, ...m, at, way: -1 }); return node; };
  const pose = (node, list, t) => {
    let x = 0, y = 0, z = 0, s = 1, r = 0, o = 1, cut = 0;
    for (const m of list) {
      const k = seg(t, m.at, m.dur, m.ease), q = m.way > 0 ? 1 - k : k;
      x += (m.x || 0) * q; y += (m.y || 0) * q; z += (m.z || 0) * q; r += (m.r || 0) * q; s *= 1 + ((m.s ?? 1) - 1) * q;
      if (m.o !== undefined) o *= clamp(1 + (m.o - 1) * q); else if (m.way > 0 && t < m.at) o = 0;
      if (m.wipe) cut = Math.max(cut, q);
    }
    node.style.opacity = o;
    node.style.transform = x || y || z || r || s !== 1 ? `translate3d(${x}px,${y}px,${z}px) rotate(${r}deg) scale(${s})` : "none";
    node.style.clipPath = cut > .001 ? `inset(-20% ${cut * 104 - 4}% -20% -4%)` : "none";
  };

  /* ---------- helpers for scenes ---------- */
  const box = (node, within) => { // layout position, ignoring any movement
    let x = 0, y = 0;
    for (let n = node; n && n !== within; n = n.offsetParent) { x += n.offsetLeft; y += n.offsetTop; }
    return { x, y, w: node.offsetWidth, h: node.offsetHeight, cx: x + node.offsetWidth / 2, cy: y + node.offsetHeight / 2, r: x + node.offsetWidth, b: y + node.offsetHeight };
  };
  const wires = body => svg(body, "svg", { class: "wires", width: body.clientWidth, height: body.clientHeight, viewBox: `0 0 ${body.clientWidth} ${body.clientHeight}` });
  /* A line that draws itself, then carries dots along it: payments, messages, trades. */
  const wire = (sc, layer, d, at, { color = look.stroke || C.accent, dots = 2, arrow = true, dur = .5 } = {}) => {
    const p = svg(layer, "path", { d, fill: "none", stroke: color, "stroke-width": 5, "stroke-linecap": "round", "stroke-linejoin": "round" }), len = p.getTotalLength();
    p.setAttribute("stroke-dasharray", `${len} ${len}`);
    const a = p.getPointAtLength(Math.max(0, len - 2)), b = p.getPointAtLength(len), turn = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI;
    const tip = arrow && svg(layer, "path", { d: "M-20 -12 L0 0 L-20 12", fill: "none", stroke: color, "stroke-width": 5, "stroke-linecap": "round", "stroke-linejoin": "round", transform: `translate(${b.x} ${b.y}) rotate(${turn})` });
    const balls = Array.from({ length: look.flat ? 0 : dots }, () => svg(layer, "circle", { r: 8, fill: color }));
    sc.act(t => {
      const k = seg(t, at, dur, "io");
      p.setAttribute("stroke-dashoffset", len * (1 - k)); p.setAttribute("opacity", k > 0 ? 1 : 0);
      if (tip) tip.setAttribute("opacity", seg(t, at + dur - .1, .15));
      balls.forEach((c, i) => { const f = (((t - at - dur) * 150 / Math.max(len, 150) + i / dots) % 1 + 1) % 1, q = p.getPointAtLength(f * len); c.setAttribute("cx", q.x); c.setAttribute("cy", q.y); c.setAttribute("opacity", t > at + dur ? Math.min(1, f * 6, (1 - f) * 6) : 0); });
    });
    return p;
  };
  const count = (sc, node, value, at, { from = 0, dur = 1.3, prefix = "", unit = "" } = {}) => sc.act(t => { node.textContent = prefix + fmt(lerp(from, value, seg(t, at, dur)), value) + unit; });
  const words = (sc, node, text, at, gap = .09) => { node.textContent = ""; text.split(/\s+/).forEach((w, i) => { enter(el(node, "span", "w", w), at + i * gap); node.append(" "); }); };

  /* ---------- text that always fits ---------- */
  const spill = n => { // a word that runs into the padding, which scrollWidth does not report
    const css = getComputedStyle(n); if (css.display.startsWith("inline") || ![...n.childNodes].some(c => c.nodeType === 3 && c.data.trim())) return false;
    const text = document.createRange(); text.selectNodeContents(n);
    return text.getBoundingClientRect().width / D.scale > n.clientWidth - parseFloat(css.paddingLeft) - parseFloat(css.paddingRight) + 4;
  };
  const wide = n => n.scrollWidth > n.clientWidth + 2 || (n.classList.contains("fit") && [n, ...n.querySelectorAll("*")].some(spill)); // a word longer than its box
  const outside = body => [...body.children, ...body.querySelectorAll(".fit,.tr")].some(n => { if (n.ownerSVGElement !== undefined) return false; const b = box(n, body); return b.x < -2 || b.y < -2 || b.r > body.clientWidth + 2 || b.b > body.clientHeight + 2; });
  const fit = (sc, most) => {
    const inner = sc.inner, head = sc.head, body = sc.body, room = inner.clientHeight;
    let hk = 1; // the title may use a third of the height
    const hero = inner.classList.contains("hero");
    while (hk > .5 && head && (head.offsetHeight > room * (hero ? .95 : .36) || wide(head) || wide(head.lastChild))) { hk -= .04; inner.style.setProperty("--hk", hk); }
    if (hk <= .5) problems.push({ scene: sc.n, text: "the title is too long, even at the smallest size. Shorten it." });
    if (!body) return;
    let k = most;
    const used = () => { const b = [...body.children].map(n => box(n, body)); return Math.max(...b.map(x => x.b)) - Math.min(...b.map(x => x.y)); };
    const bad = () => (k > 1 && used() > body.clientHeight * .86) || outside(body) || [...body.querySelectorAll(".fit")].some(wide);
    inner.style.setProperty("--k", k);
    while (k > .62 && bad()) { k -= .04; inner.style.setProperty("--k", k); }
    if (bad()) problems.push({ scene: sc.n, text: "the content does not fit, even at the smallest readable size. Shorten the text or split the scene." });
    sc.k = k;
  };

  /* ---------- the change from one scene to the next: k runs 0 to 1 ---------- */
  const sweep = () => document.getElementById("sweep");
  const CUTS = {
    slide: (a, b, k) => { a.style.transform = `translateX(${-k * W * .22}px)`; a.style.opacity = clamp(1 - k * 1.8); b.style.transform = `translateX(${(1 - k) * W * .22}px)`; b.style.opacity = clamp(k * 1.8 - .8); },
    dip: (a, b, k) => { a.style.opacity = clamp(1 - k * 2); b.style.opacity = clamp(k * 2 - 1); },
    bar: (a, b, k) => { a.style.opacity = k < .5 ? 1 : 0; b.style.opacity = k < .5 ? 0 : 1; sweep().style.transform = `translateX(${lerp(-1.15, 1.15, k) * W}px)`; },
    scroll: (a, b, k) => { a.style.transform = `translateY(${-k * H}px)`; b.style.transform = `translateY(${(1 - k) * H}px)`; },
    iris: (a, b, k) => { b.style.clipPath = `circle(${k * 75}% at 50% 50%)`; },
    zoom: (a, b, k) => { a.style.transform = `scale(${1 + k * .7})`; a.style.opacity = clamp(1 - k * 1.8); b.style.transform = `scale(${.7 + .3 * k})`; b.style.opacity = clamp(k * 1.8 - .8); },
    glitch: (a, b, k) => { const on = k < .5 ? a : b, off = on === a ? b : a, q = Math.floor(k * 6); off.style.opacity = 0; on.style.opacity = 1; on.style.transform = k > 0 && k < 1 ? `translateX(${(hash(q) - .5) * 70}px) skewX(${(hash(q + 9) - .5) * 5}deg)` : "none"; },
  };

  /* ---------- drawing one frame ---------- */
  const always = [];
  const draw = t => {
    t = clamp(t, 0, D.total - .001);
    scenes.forEach((sc, i) => {
      const half = look.cutDur / 2, from = i ? sc.start - half : -1, to = i < scenes.length - 1 ? sc.end + half : 1e9, on = t >= from && t < to;
      sc.el.style.visibility = on ? "visible" : "hidden"; sc.live = on;
      if (!on) return;
      sc.el.style.transform = "none"; sc.el.style.opacity = 1; sc.el.style.clipPath = "none";
    });
    if (sweep()) sweep().style.transform = "translateX(-200%)";
    for (let i = 1; i < scenes.length; i++) {
      const at = scenes[i].start - look.cutDur / 2;
      if (t >= at && t < at + look.cutDur) CUTS[look.cut](scenes[i - 1].el, scenes[i].el, seg(t, at, look.cutDur, "io"));
    }
    scenes.forEach(sc => { if (sc.live) { sc.nodes.forEach(n => pose(n, moves.get(n), t)); sc.acts.forEach(f => f(t)); } });
    always.forEach(f => f(t));
  };

  /* ---------- building ---------- */
  const build = () => {
    const film = document.getElementById("film");
    D.scenes.forEach((s, n) => {
      const type = s.type === "custom" ? s.module.split("/").pop().replace(/\.js$/, "") : s.type;
      if (!types[type]) throw new Error(`Scene ${n + 1}: no scene type called "${type}"${s.type === "custom" ? `. ${s.module} must call Kit.scene("${type}", ...)` : ""}`);
      const node = el(film, "section", `scene t-${type} n${n % 4}`), inner = el(node, "div", "inner"), sc = { n: n + 1, s, el: node, inner, start: s.start, end: s.end, talkEnd: s.talkEnd, at: s.at || [], acts: [], nodes: [], k: 1 };
      sc.act = f => sc.acts.push(f);
      sc.when = i => sc.at[i] ?? sc.start + .5 + i * .4;
      const def = types[type];
      if (s.title && !def.ownTitle) {
        sc.head = el(inner, "header");
        if (s.kicker) enter(el(sc.head, "div", "kicker", s.kicker), n ? s.start + .05 : -1, look.head);
        enter(el(sc.head, "h1", "", s.title), n ? s.start + .12 : -1, look.head); // the first frame is never empty
      }
      if (def.hero) inner.classList.add("hero");
      if (def.build) { sc.body = el(inner, "div", "body"); def.build(sc, s, sc.body); }
      if (s.source || s.note) enter(el(inner, "div", "source", s.source ? "Source: " + s.source : s.note), s.start + .5, { y: 0, x: 0, z: 0, s: 1, r: 0, o: 0, wipe: 0 });
      fit(sc, def.grow || 1);
      if (def.after) def.after(sc, s, sc.body);
      sc.nodes = [...node.querySelectorAll("*")].filter(x => moves.has(x));
      scenes.push(sc);
    });
    const caps = document.getElementById("captions"), cap = el(caps, "div", "cap");
    let shown = null; caps.style.opacity = 0;
    always.push(t => { const c = D.captions.find(c => t >= c.start && t < c.end) || null; if (c !== shown) { shown = c; cap.textContent = c ? c.text : ""; caps.style.opacity = c ? 1 : 0; } });
    const bar = document.getElementById("progress");
    always.push(t => { bar.style.transform = `scaleX(${t / D.total})`; });
    const clock = document.getElementById("clock");
    if (clock) always.push(t => { const s = Math.floor(t); clock.textContent = `T+${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`; });
    if (window.KitBackdrop) window.KitBackdrop({ always, scenes, look });
  };
  const boot = async () => {
    await Promise.all([...document.fonts].map(f => f.load().catch(() => 0)));
    if (window.Kit3D) await window.Kit3D;
    build();
    draw(0);
    addEventListener("hf-seek", e => draw(e.detail.time));
    return problems;
  };
  return { D, W, H, tall, C, look, clamp, lerp, seg, hash, el, svg, fmt, enter, leave, box, wires, wire, count, words, always, scenes, problems, draw, boot,
    scene: (name, def) => { types[name] = typeof def === "function" ? { build: def } : def; } };
})();
