// The flat scene types. Each one builds its HTML once; everything that moves is registered with enter() or act().
// build(sc, s, body) runs before text is fitted; after(sc, s, body) runs when sizes are final (lines, arrows, charts).
"use strict";
(() => {
  const { D, W, H, tall, C, look, clamp, lerp, seg, el, svg, fmt, enter, box, wires, wire, count, words, scene } = Kit;
  const name = D.styleName, sideways = tall || ["newsroom", "boardroom", "incident"].includes(name);
  const COLORS = [C.accent, C.accent2, C.ink, C.soft, "#e07a5f", "#8d99ae"];
  const labelled = (parent, cls, item, i) => {
    const n = el(parent, "div", cls + " fit"), d = typeof item === "string" ? { label: item } : item;
    el(n, "span", "num", String(i + 1)); const t = el(n, "div", "txt"); el(t, "div", "lab", d.label); if (d.note) el(t, "div", "sub", d.note);
    return n;
  };

  scene("title", { hero: true, build(sc, s, body) { if (s.sub) enter(el(body, "p", "lead", s.sub), sc.start + (sc.n > 1 ? .5 : .35)); else body.remove(), sc.body = null; } });

  scene("statement", { hero: true, grow: 1.5, build(sc, s, body) { body.classList.add("big"); words(sc, el(body, "p", "huge"), s.text, sc.start + .25, Math.min(.16, (sc.talkEnd - sc.start) * .5 / s.text.split(" ").length)); } });

  scene("quote", { hero: true, grow: 1.3, build(sc, s, body) {
    body.classList.add("big"); const q = el(body, "p", "huge quote"); words(sc, q, `\u201c${s.text}\u201d`, sc.start + .25, .08);
    if (s.by) enter(el(body, "p", "lead", s.by), sc.start + .6 + s.text.split(" ").length * .08);
  } });

  scene("number", { hero: true, build(sc, s, body) {
    body.classList.add("big"); const n = enter(el(body, "div", "figure fit"), sc.start + .2), at = sc.start + .3;
    n.textContent = (s.prefix || "") + fmt(s.value) + (s.unit || ""); // measured at full width
    enter(el(body, "p", "lead", s.label), sc.start + .7);
    count(sc, n, s.value, at, { from: s.from ?? 0, prefix: s.prefix, unit: s.unit, dur: 1.5 });
  } });

  scene("points", { grow: 1.6, build(sc, s, body) {
    const list = el(body, "div", "points"), n = s.items.length; list.dataset.n = tall ? 1 : n <= 3 ? n : n === 4 ? 2 : 3; list.style.setProperty("--n", list.dataset.n);
    s.items.forEach((x, i) => { const c = enter(labelled(list, "item", x, i), sc.when(i)); c.style.setProperty("--i", i); });
  } });

  scene("flow", { grow: 1.6, build(sc, s, body) {
    const row = el(body, "div", "flow"), n = s.steps.length, cols = tall ? 1 : n <= 4 ? n : Math.ceil(n / 2);
    row.style.setProperty("--n", cols); sc.cols = cols;
    sc.steps = s.steps.map((x, i) => enter(labelled(row, "node", x, i), sc.when(i)));
  }, after(sc, s, body) {
    const g = wires(body), b = sc.steps.map(n => box(n, body));
    for (let i = 1; i < b.length; i++) {
      const p = b[i - 1], q = b[i], at = Math.max(sc.when(i) - .35, sc.when(i - 1) + .1);
      const d = Math.abs(p.cy - q.cy) < 8 ? `M${p.r + 12} ${p.cy} L${q.x - 14} ${q.cy}`
        : tall ? `M${p.cx} ${p.b + 8} L${q.cx} ${q.y - 12}`
        : `M${p.cx} ${p.b + 8} V${(p.b + q.y) / 2} H${q.cx} V${q.y - 12}`;
      wire(sc, g, d, at, { dots: 1, dur: .35 });
    }
  } });

  scene("decision", { grow: 1.15, build(sc, s, body) {
    body.classList.add("tree"); let i = 0;
    sc.q = enter(el(body, "div", "ask fit", s.question), sc.when(i++));
    const cols = el(body, "div", "branches");
    sc.pills = ["yes", "no"].map(side => {
      const c = el(cols, "div", "branch " + side), pill = enter(el(c, "div", "pill fit", s[side].label), sc.when(i++));
      s[side].items.forEach(x => enter(el(c, "div", "leaf fit", x), sc.when(i++)));
      return pill;
    });
  }, after(sc, s, body) {
    const g = wires(body), q = box(sc.q, body), first = 1, second = 2 + s.yes.items.length;
    sc.pills.map(p => box(p, body)).forEach((p, k) => wire(sc, g, `M${q.cx} ${q.b + 6} V${(q.b + p.y) / 2} H${p.cx} V${p.y - 12}`, sc.when(k ? second : first) - .45, { color: look.stroke || (k ? C.accent2 : C.accent), dots: 1 }));
  } });

  scene("timeline", { grow: 1.4, build(sc, s, body) {
    const row = el(body, "div", "timeline"); row.style.setProperty("--n", s.events.length);
    sc.dots = s.events.map((e, i) => {
      const c = el(row, "div", "event" + (e.flag ? " flag" : "")), at = sc.when(i);
      enter(el(c, "div", "clock fit", e.when), at); const dot = enter(el(c, "div", "dot"), at, { s: 0, x: 0, y: 0, z: 0, r: 0, wipe: 0, ease: "back", dur: .35 });
      const t = enter(el(c, "div", "what fit"), at + .1); el(t, "div", "lab", e.label); if (e.note) el(t, "div", "sub", e.note);
      return dot;
    });
  }, after(sc, s, body) {
    const g = wires(body), b = sc.dots.map(d => box(d, body)); g.classList.add("under");
    for (let i = 1; i < b.length; i++) wire(sc, g, `M${b[i - 1].cx} ${b[i - 1].cy} L${b[i].cx} ${b[i].cy}`, Math.max(sc.when(i) - .4, sc.when(i - 1)), { arrow: false, dots: 0, dur: .4, color: s.events[i].flag ? C.warn : look.stroke || C.accent });
  } });

  scene("compare", { grow: 1.25, build(sc, s, body) {
    const row = el(body, "div", "compare"), last = s.verdict ? sc.when(2) : sc.talkEnd - .4;
    [s.left, s.right].forEach((side, k) => {
      const from = sc.when(k), to = k ? last : sc.when(1), p = enter(el(row, "div", "panel p" + k), from);
      el(p, "h2", "fit", side.heading); side.rows.forEach((r, i) => enter(el(p, "div", "line fit", r), from + .25 + Math.min(.45, Math.max(.12, (to - from - .5) / side.rows.length)) * i));
    });
    if (s.verdict) enter(el(body, "div", "verdict fit", s.verdict), sc.when(2));
  } });

  scene("table", { grow: 1.4, build(sc, s, body) {
    const t = el(body, "div", "table"); t.style.setProperty("--n", s.columns.length);
    const head = enter(el(t, "div", "tr th"), sc.start + .3); s.columns.forEach(c => el(head, "div", "td fit", c));
    s.rows.forEach((r, i) => { const row = enter(el(t, "div", "tr" + (s.highlight === i + 1 ? " hi" : "")), sc.when(i)); r.forEach(c => { const x = String(c), bad = x.startsWith("!"); el(row, "div", "td fit" + (bad ? " bad" : /^[-+$\u20ac\u00a3]?[\d.,]+\s?[%a-zA-Z]{0,3}$/.test(x) ? " figure-cell" : ""), bad ? x.slice(1) : x); }); });
  } });

  scene("bars", { grow: 1.15, build(sc, s, body) {
    const top = Math.max(...s.values) || 1, chart = el(body, "div", "bars " + (sideways ? "across" : "up"));
    s.values.forEach((v, i) => {
      const c = el(chart, "div", "bar" + (s.labels[i] === s.highlight ? " hi" : "")), at = sc.when(i), lab = enter(el(c, "div", "lab fit", s.labels[i]), at, { x: 0, z: 0 }), track = el(c, "div", "track"), fill = el(track, "i"), num = el(track, "b", "", (s.prefix || "") + fmt(v, s.values) + (s.unit || ""));
      sc.act(t => { const k = seg(t, at, 1), size = v / top * 100 * k; if (sideways) { fill.style.width = `calc((100% - 5.2em) * ${size / 100})`; num.style.left = `calc((100% - 5.2em) * ${size / 100} + .4em)`; } else { fill.style.height = `calc((100% - 1.7em) * ${size / 100})`; num.style.bottom = `calc((100% - 1.7em) * ${size / 100} + .2em)`; } num.style.opacity = clamp((t - at) * 4); num.textContent = (s.prefix || "") + fmt(v * k, s.values) + (s.unit || ""); });
    });
  } });

  scene("line", { build(sc, s, body) { body.classList.add("plot"); }, after(sc, s, body) {
    const w = body.clientWidth, h = body.clientHeight, g = wires(body), n = s.values.length, fs = tall ? 40 : 34, lo = Math.min(0, ...s.values), hi = Math.max(...s.values), least = Math.min(...s.values), step = 10 ** Math.floor(Math.log10(hi - least || 1)), base = least > hi * .5 && hi > least ? Math.floor((least - (hi - least) * .6) / step) * step : lo; // a high, flat series is easier to read on a cut scale, and the picture says so
    const X = i => 90 + i * (w - 180) / (n - 1), Y = v => h - fs * 2.2 - (v - base) / (hi - base || 1) * (h - fs * 5), room = (w - 180) / (n - 1);
    const wide = t => String(t).length * fs * .58, text = (v, like = s.values) => (s.prefix || "") + fmt(v, like) + (s.unit || "");
    const every = Math.ceil(Math.max(...s.labels.map(wide)) / (room - 14)), all = Math.max(...s.values.map(v => wide(text(v)))) < room - 10, peak = s.values.indexOf(hi);
    const d = s.values.map((v, i) => `${i ? "L" : "M"}${X(i)} ${Y(v)}`).join(" "), uid = "clip" + sc.n;
    svg(g, "line", { x1: 60, x2: w - 60, y1: h - fs * 1.7, y2: h - fs * 1.7, stroke: C.soft, "stroke-width": 2, opacity: .5 });
    const cp = svg(svg(g, "defs"), "clipPath", { id: uid }), win = svg(cp, "rect", { x: 0, y: -40, width: 0, height: h + 80 });
    const zero = lo < 0 ? Y(0) : h - fs * 1.7; // shade from zero, so gains and losses look different
    if (lo < 0) svg(g, "line", { x1: 60, x2: w - 60, y1: zero, y2: zero, stroke: C.ink, "stroke-width": 3, opacity: .7 });
    if (base > 0) svg(g, "text", { x: w - 60, y: h - fs * 2, "text-anchor": "end", "font-size": 28, fill: C.soft }, `Scale starts at ${text(+base.toFixed(6), +base.toFixed(6))}`);
    else svg(g, "path", { d: `${d} L${X(n - 1)} ${zero} L${X(0)} ${zero} Z`, fill: look.stroke || C.accent, opacity: .16, "clip-path": `url(#${uid})` });
    svg(g, "path", { d, fill: "none", stroke: look.stroke || C.accent, "stroke-width": 9, "stroke-linejoin": "round", "stroke-linecap": "round", "clip-path": `url(#${uid})` });
    const from = sc.when(0), to = Math.max(from + 1.2, sc.when(n - 1));
    sc.act(t => win.setAttribute("width", X(0) + (X(n - 1) - X(0) + 12) * seg(t, from, to - from, "linear") + (t > to ? 80 : 0)));
    s.values.forEach((v, i) => {
      const at = lerp(from, to, i / (n - 1)), p = enter(svg(g, "g"), at, { x: 0, y: 0, z: 0, r: 0, s: .4, o: 0, wipe: 0, dur: .3 }); p.style.transformBox = "fill-box"; p.style.transformOrigin = "center";
      svg(p, "circle", { cx: X(i), cy: Y(v), r: 12, fill: C.accent2 });
      if (all || i === 0 || i === n - 1 || i === peak) svg(p, "text", { x: X(i), y: Y(v) - 30, class: "val", "text-anchor": i === n - 1 && !all ? "end" : i === 0 && !all ? "start" : "middle", "font-size": fs, "font-weight": 700, fill: C.ink }, text(v));
      if (i % every === 0) svg(g, "text", { x: X(i), y: h - fs * .5, "text-anchor": "middle", "font-size": fs * .85, fill: C.soft }, s.labels[i]);
    });
  } });

  scene("race", { build(sc, s, body) { body.classList.add("plot"); }, after(sc, s, body) {
    const w = body.clientWidth, h = body.clientHeight, n = s.labels.length, from = sc.start + .6, to = Math.max(from + 2, sc.talkEnd - .3), figures = s.series.flatMap(x => x.values), top = Math.max(...figures), step = Math.min(170, h / s.series.length), left = Math.min(w * .32, 26 * Math.max(...s.series.map(x => x.name.length)));
    const big = el(body, "div", "stamp"), rows = s.series.map((x, i) => { const r = el(body, "div", "runner" + (x.name === s.highlight ? " hi" : "")); el(r, "span", "lab", x.name).style.width = left + "px"; const bar = el(r, "i"); bar.style.height = step * .62 + "px"; r.style.height = step * .62 + "px"; return { ...x, r, bar, num: el(r, "b") }; });
    const where = t => (n - 1) * seg(t, from, to - from, "linear"), RANKS = 9;
    const value = (v, p) => { const i = Math.min(n - 2, Math.floor(p)); return lerp(v[i], v[i + 1], p - i); };
    sc.act(t => {
      const p = where(t); big.textContent = s.labels[Math.round(p)];
      rows.forEach(a => { const v = value(a.values, p), rank = Array.from({ length: RANKS }, (_, k) => { const q = where(t + (k / (RANKS - 1) - .5) * .5), mine = value(a.values, q); return rows.filter((b, j) => { const his = value(b.values, q); return his > mine || (his === mine && j < rows.indexOf(a)); }).length; }).reduce((x, y) => x + y) / RANKS; a.r.style.transform = `translateY(${rank * step}px)`; a.bar.style.width = (w - left - 230) * v / top * seg(t, sc.start + .2, .5) + "px"; a.num.textContent = fmt(Math.abs(p - Math.round(p)) < 1e-6 ? a.values[Math.round(p)] : v, figures) + (s.unit || ""); });
    });
  } });

  scene("share", { grow: 1.1, build(sc, s, body) {
    const sum = s.values.reduce((a, b) => a + b, 0) || 1, strip = el(body, "div", "strip"), key = el(body, "div", "key");
    s.values.forEach((v, i) => {
      const at = sc.when(i), hi = s.labels[i] === s.highlight, c = s.highlight ? (hi ? C.accent2 : C.accent) : COLORS[i % COLORS.length], p = el(strip, "i", hi ? "hi" : ""); p.style.background = c; if (s.highlight && !hi) p.style.opacity = 1 - i * .12;
      sc.act(t => { p.style.width = v / sum * 100 * seg(t, at, .8) + "%"; });
      const r = enter(el(key, "div", "row fit"), at); const sw = el(r, "span", "sw"); sw.style.background = c; sw.style.opacity = p.style.opacity || 1; el(r, "span", "lab", s.labels[i]); el(r, "b", "", fmt(v, s.values) + (s.unit || ""));
    });
  } });

  scene("radar", { build(sc, s, body) { body.classList.add("plot"); }, after(sc, s, body) {
    const w = body.clientWidth, h = body.clientHeight, g = wires(body), n = s.labels.length, fs = tall ? 36 : 30, keys = s.series.length * 60, cx = tall ? w / 2 : w * .4, R = Math.min(w * .3, (h - (tall ? keys : 0)) * .43), cy = (h - (tall ? keys + 20 : 0)) * .53, max = s.max || Math.max(...s.series.flatMap(x => x.values));
    const small = Math.max(22, Math.min(fs, (tall ? w / 2 - R : cx - R) * .92 / (.56 * Math.max(...s.labels.map(l => l.length)))));
    const pt = (i, v) => { const a = i * 2 * Math.PI / n - Math.PI / 2; return [cx + Math.cos(a) * R * v / max, cy + Math.sin(a) * R * v / max]; };
    [.25, .5, .75, 1].forEach(f => svg(g, "polygon", { points: s.labels.map((_, i) => pt(i, max * f)).join(" "), fill: "none", stroke: C.soft, "stroke-width": 2, opacity: .45 }));
    s.labels.forEach((l, i) => { const [x, y] = pt(i, max * 1.13), a = Math.cos(i * 2 * Math.PI / n - Math.PI / 2); svg(g, "text", { x, y: y + 9, "text-anchor": a > .2 ? "start" : a < -.2 ? "end" : "middle", "font-size": small, fill: C.ink }, l); });
    s.series.forEach((x, k) => {
      const c = COLORS[k], at = sc.when(k), poly = svg(g, "polygon", { fill: c, "fill-opacity": .2, stroke: c, "stroke-width": 6, "stroke-linejoin": "round" });
      sc.act(t => poly.setAttribute("points", x.values.map((v, i) => pt(i, v * seg(t, at, 1))).join(" ")));
      const y = tall ? h - keys + k * 60 + 30 : cy - keys / 2 + k * 70, q = enter(svg(g, "g"), at, { x: 0, y: 0, z: 0, s: 1, r: 0, o: 0, wipe: 0 }), kx = tall ? w * .2 : w * .74;
      svg(q, "rect", { x: kx, y: y - 28, width: 36, height: 36, rx: 6, fill: c }); svg(q, "text", { x: kx + 56, y, "font-size": fs + 6, "font-weight": 700, fill: C.ink }, x.name);
    });
  } });

  /* Podcast scenes: who is speaking, and the real level of the voice. */
  scene("talk", { build(sc, s, body) {
    body.classList.add("talk"); const people = el(body, "div", "people");
    const who = D.people.map(p => ({ ...p, n: el(people, "div", "person fit", p.name) })), wave = el(body, "div", "wave"), N = tall ? 41 : 81, bars = Array.from({ length: N }, () => el(wave, "i"));
    sc.act(t => {
      const now = D.turns.find(x => t >= x.start && t < x.end);
      who.forEach(p => { p.n.classList.toggle("on", !!now && now.voice === p.voice); });
      bars.forEach((b, i) => { const v = D.levels[Math.round((t + (i - (N - 1) / 2) * .05) * 20)] || 0, edge = 1 - Math.abs(i / (N - 1) * 2 - 1) ** 3; b.style.transform = `scaleY(${.03 + v / 99 * .97 * edge})`; b.style.opacity = i <= (N - 1) / 2 ? 1 : .35; });
    });
  } });

  /* ---------- moving backgrounds ---------- */
  window.KitBackdrop = ({ always, scenes }) => {
    const bg = document.getElementById("bg");
    if (name !== "future" && !D.lights) { if (name === "corporate") always.push(t => { bg.style.backgroundPosition = `${Math.sin(t * .1) * 60}px ${Math.cos(t * .08) * 40}px`; }); return; }
    const canvas = el(bg, "canvas"); canvas.width = W / 2; canvas.height = H / 2;
    const gl = canvas.getContext("webgl", { preserveDrawingBuffer: true }); if (!gl) return;
    const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
    const fs = `precision highp float; uniform float T,GRID; uniform vec2 R,SUN; uniform vec3 A,B,LO,HI;
      float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
      float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<4;i++){v+=a*noise(p);p=p*2.03+7.1;a*=.5;}return v;}
      void main(){ vec2 uv=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y)/R.y; vec3 c=mix(HI,LO,uv.y); c+=A*pow(fbm(uv*2.2+vec2(T*.04,-T*.025)),3.)*.5;
      vec2 d=uv-SUN; float r=length(d),an=atan(d.y,d.x); c+=mix(A,vec3(1.),.2)*(pow(noise(vec2(an*9.+T*.3,T*.1)),3.)+.6*pow(noise(vec2(an*23.-T*.4,3.)),4.))*exp(-r*1.3)*.6;
      if(uv.y>.7){float z=.12/(uv.y-.68);vec2 g=vec2((uv.x-R.x/R.y*.5)*z*7.,z*3.+T*.3);float l=max(smoothstep(.46,.5,abs(fract(g.x)-.5)),smoothstep(.45,.5,abs(fract(g.y)-.5)));c+=B*l*smoothstep(.7,1.,uv.y)*GRID*.35;}
      gl_FragColor=vec4(c/(1.+c*.3),1.); }`;
    const prog = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, "attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}"], [gl.FRAGMENT_SHADER, fs]]) { const sh = gl.createShader(type); gl.shaderSource(sh, src); gl.compileShader(sh); if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(sh)); gl.attachShader(prog, sh); }
    gl.linkProgram(prog); gl.useProgram(prog); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    const u = k => gl.getUniformLocation(prog, k); gl.viewport(0, 0, canvas.width, canvas.height); gl.uniform2f(u("R"), canvas.width, canvas.height); gl.uniform3fv(u("LO"), rgb(C.bg2)); gl.uniform3fv(u("HI"), rgb(C.bg1)); gl.uniform1f(u("GRID"), name === "future" ? 1 : 0);
    const uT = u("T"), uS = u("SUN"), uA = u("A"), uB = u("B"), a = rgb(C.accent), b = rgb(C.accent2);
    always.push(t => { const i = scenes.findIndex(s => t < s.end), k = Math.max(0, i) % 2; gl.uniform1f(uT, t); gl.uniform2f(uS, W / H * (.5 + .4 * Math.sin(t * .11 + 1)), -.08); gl.uniform3fv(uA, k ? b : a); gl.uniform3fv(uB, k ? a : b); gl.drawArrays(gl.TRIANGLES, 0, 3); });
  };
})();
