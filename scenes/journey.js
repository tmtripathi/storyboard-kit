// A journey map: the stages somebody goes through, how each one feels, and (optionally) how it feels after a change.
// Storyboard: {"type": "custom", "module": "scenes/journey.js", "title": "...", "items": ["Ask", "Wait", "Done", "new way"],
//   "data": {"stages": [{"label": "Ask", "note": "By email", "feel": "good"}, {"label": "Wait", "feel": "bad", "next": "good"}, ...]}}
// feel: great, good, mixed, poor, bad. Words, not scores, so the picture never looks like a measurement.
// next: how that stage feels after the change. Add one extra item at the end: the phrase that says the change.
// focus: 2 shows the whole map at once and picks out stage 2 ("you are here"). Then one item is enough.
// 2 to 6 stages (5 in a reel). Wide runs left to right, higher is better. A reel runs top to bottom, further right is better.
Kit.scene("journey", {
  grow: 1.25, // short labels may be larger
  build(sc, s, body) {
    const { el, enter, tall } = Kit, { stages = [], focus } = s.data || {}, n = stages.length, LEVELS = ["bad", "poor", "mixed", "good", "great"];
    if (n < 2 || n > (tall ? 5 : 6)) Kit.problems.push({ scene: sc.n, text: `the journey has ${n} stages; this scene fits 2 to ${tall ? 5 : 6}.` });
    if (focus !== undefined && !stages[focus - 1]) Kit.problems.push({ scene: sc.n, text: `"focus" is ${focus}, but the stages are numbered 1 to ${n}.` });
    const level = word => { const i = LEVELS.indexOf(word); if (i < 0) Kit.problems.push({ scene: sc.n, text: `"${word}" is not a feel. Choose from: ${LEVELS.join(", ")}.` }); return Math.max(0, i) / 4; };
    body.classList.add("space");
    sc.lv = stages.map(x => level(x.feel)); sc.nx = stages.map((x, i) => x.next ? level(x.next) : sc.lv[i]);
    sc.change = stages.some(x => x.next);
    sc.from = i => focus ? sc.start + .3 + i * .12 : sc.when(i);
    sc.names = stages.map((x, i) => {
      const b = el(body, "div", "fit"); el(b, "div", "lab", x.label); if (x.note) el(b, "div", "sub", x.note);
      b.style.cssText = tall ? `position:absolute;left:0;width:46%;top:${(i + .5) * 100 / n}%;translate:0 -50%` : `position:absolute;left:${(i + .04) * 100 / n}%;width:${92 / n}%;top:70%;text-align:center`;
      return enter(b, sc.from(i));
    });
  },
  after(sc, s, body) {
    const { svg, seg, lerp, clamp, tall, C } = Kit, { stages = [], focus } = s.data || {}, n = stages.length, W = body.clientWidth, H = body.clientHeight, layer = Kit.wires(body);
    const R = tall ? 46 : Math.min(50, H * .085), line = Kit.look.stroke || C.accent, tone = v => v < .5 ? C.warn : C.accent;
    const better = ["incident", "whiteboard"].includes(Kit.D.styleName) ? C.accent : C.accent2; // their second colour is a red, which would read as a problem
    const point = (v, i) => tall ? [lerp(W * .56 + R, W - R - 8, v), (i + .5) * H / n] : [(i + .5) * W / n, lerp(H * .62 - R, R + 8, v)];
    const path = (lv, i) => { // from stage i to the next, leaving and arriving level
      const [x, y] = point(lv[i], i), [u, v] = point(lv[i + 1], i + 1);
      return tall ? `M${x} ${y} C${x} ${(y + v) / 2} ${u} ${(y + v) / 2} ${u} ${v}` : `M${x} ${y} C${(x + u) / 2} ${y} ${(x + u) / 2} ${v} ${u} ${v}`;
    };
    const turn = sc.change && !focus ? sc.when(n) : 1e9; // the moment the change is named
    const old = t => 1 - .75 * seg(t, turn, .8), picked = (i, t) => focus && i !== focus - 1 ? 1 - .65 * seg(t, sc.when(0), .6) : 1;
    const road = (lv, color, start, show) => { for (let i = 0; i < n - 1; i++) {
      const p = svg(layer, "path", { d: path(lv, i), fill: "none", stroke: color, "stroke-width": 8, "stroke-linecap": "round" }), len = p.getTotalLength(), gap = R + 5; p.setAttribute("stroke-dashoffset", -gap); // stops at the edge of each face
      sc.act(t => { const [at, dur] = start(i), k = seg(t, at, dur, "io"); p.setAttribute("stroke-dasharray", `${Math.max(0, len - gap * 2) * k} ${len * 2}`); p.setAttribute("opacity", k > 0 ? show(t) : 0); });
    } };
    const face = (v, i, color, at, show) => { // the mouth says it without colour
      const [x, y] = point(v, i), g = svg(layer, "g"), bend = (v - .5) * R * .9, ink = { stroke: C.bg2, "stroke-width": R * .13, "stroke-linecap": "round", fill: "none" };
      svg(g, "circle", { r: R, fill: color, stroke: C.bg2, "stroke-width": 6 });
      for (const q of [-1, 1]) svg(g, "circle", { cx: q * R * .34, cy: -R * .22, r: R * .1, fill: C.bg2 });
      svg(g, "path", { d: `M${-R * .42} ${R * .32 - bend * .4} Q0 ${R * .32 + bend} ${R * .42} ${R * .32 - bend * .4}`, ...ink });
      sc.act(t => { const big = focus === i + 1 ? 1 + .3 * seg(t, sc.when(0), .6, "back") : 1; g.setAttribute("transform", `translate(${x} ${y}) scale(${seg(t, at, .45, "back") * big})`); g.setAttribute("opacity", show(t)); });
    };
    road(sc.lv, line, i => { const b = sc.from(i + 1), a = Math.max(sc.from(i) + .2, b - .9); return [a, Math.max(.1, b - a)]; }, t => focus ? 1 - .65 * seg(t, sc.when(0), .6) : old(t));
    if (turn < 1e9) road(sc.nx, better, i => [turn + i * .15, .5], () => 1);
    sc.lv.forEach((v, i) => face(v, i, tone(v), sc.from(i), t => picked(i, t) * (sc.nx[i] === v ? 1 : Math.abs(sc.nx[i] - v) < .3 ? 1 - seg(t, turn, .4) : old(t)))); // one step apart would overlap, so the old face goes
    if (turn < 1e9) sc.nx.forEach((v, i) => { if (v !== sc.lv[i]) face(v, i, better, turn + .2 + i * .15, () => 1); });
    if (focus) sc.act(t => sc.names.forEach((b, i) => { b.style.opacity = clamp((t - sc.from(i)) * 3) * picked(i, t); }));
  },
});
