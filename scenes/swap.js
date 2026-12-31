// Custom 2D scene, and a pattern to copy: two parties swap shares and cash at the same moment (delivery versus payment).
// Storyboard: {"type": "custom", "module": "scenes/swap.js", "title": "...", "items": ["Both sides ready", "The swap", "Done"],
//              "data": {"left": "Seller", "right": "Buyer", "give": "Shares", "take": "Cash", "done": "Settled"}}
// Kit.scene(name, ...) must use the file's name. "items" are not drawn here: they set WHEN things happen (sc.when(0), sc.when(1)...),
// because each one is timed to the narration phrase that mentions it.
Kit.scene("swap", {
  build(sc, s, body) {
    const d = s.data, { el, enter } = Kit;
    body.classList.add("space"); // children are placed by hand
    sc.sides = [d.left, d.right].map((name, i) => { const n = el(body, "div", "panel fit", name); n.style.cssText = `position:absolute;width:${Kit.tall ? 38 : 24}%;top:${Kit.tall ? 12 : 30}%;${i ? "right" : "left"}:0;text-align:center;font-weight:700;font-size:1.3em`; return enter(n, sc.when(0) + i * .2); });
    sc.goods = [d.give, d.take].map((name, i) => { const n = el(body, "div", "pill", name); n.style.cssText = `position:absolute;left:0;top:0;white-space:nowrap;background:${i ? Kit.C.accent2 : Kit.C.accent}`; return n; });
    sc.end3 = el(body, "div", "verdict", d.done); sc.end3.style.cssText = "position:absolute;left:50%;bottom:4%;translate:-50% 0"; enter(sc.end3, sc.when(2));
  },
  after(sc, s, body) { // sizes are final here
    const [a, b] = sc.sides.map(n => Kit.box(n, body)), at = sc.when(1), { lerp, seg, clamp } = Kit;
    sc.goods.forEach((n, i) => {
      const w = n.offsetWidth, from = i ? b : a, to = i ? a : b, y0 = from.b + 24, arc = Kit.tall ? 330 : 150;
      sc.act(t => { // everything is worked out from t, never from the frame before
        const k = seg(t, at, 1.6, "io"), x = lerp(from.cx, to.cx, k) - w / 2, y = y0 + Math.sin(k * Math.PI) * (i ? arc : -arc * (Kit.tall ? .1 : 1.45));
        n.style.transform = `translate(${x}px, ${y}px)`; n.style.opacity = clamp((t - sc.when(0) - .5) * 4);
      });
    });
  },
});
