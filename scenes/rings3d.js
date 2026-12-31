// Custom 3D scene, and a pattern to copy: the two halves of a trade, as half-rings that lock together or miss.
// Storyboard: {"type": "custom", "module": "scenes/rings3d.js", "title": "...", "items": ["first word", "second", "third"],
//              "data": {"left": "Securities", "right": "Cash", "miss": false}}
// The last item is the moment they lock (or slide past each other when "miss" is true).
const { THREE, stage, matter, tag, place, aim, add } = Kit.three, { lerp, seg, clamp, tall, C } = Kit;

const half = (() => { // half a ring with a tab at one end and a matching notch at the other
  const R = 2, r = 1.14, m = (R + r) / 2, h = .17, d = .34, c = .015, s = new THREE.Shape();
  s.moveTo(0, -R); s.absarc(0, 0, R, -Math.PI / 2, Math.PI / 2, false);
  s.lineTo(0, m + h); s.lineTo(d, m + h); s.lineTo(d, m - h); s.lineTo(0, m - h); s.lineTo(0, r);
  s.absarc(0, 0, r, Math.PI / 2, -Math.PI / 2, true);
  s.lineTo(0, -(m - h) - c); s.lineTo(-d + c, -(m - h) - c); s.lineTo(-d + c, -(m + h) + c); s.lineTo(0, -(m + h) + c); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: .5, curveSegments: 72, bevelEnabled: true, bevelSize: .035, bevelThickness: .035, bevelOffset: -.035, bevelSegments: 4 });
  return g.translate(0, 0, -.25);
})();

add("rings3d", (sc, s, body) => {
  const world = stage(), d = s.data, names = s.items || [], last = sc.when(Math.max(0, names.length - 1));
  const sides = [[d.left, C.accent, -1], [d.right, C.accent2, 1]].map(([name, color, way]) => {
    const group = new THREE.Group(), m = new THREE.Mesh(half, matter(color, { metalness: .5, roughness: .35 }));
    if (way < 0) m.rotation.z = Math.PI; m.castShadow = true; group.add(m); world.add(group);
    return { group, way, lab: tag(body, name) };
  });
  const flash = new THREE.PointLight(0xffffff, 0, 20); flash.position.set(0, 2.3, 4); world.add(flash);
  return { scene: world, draw(t) {
    aim(Math.sin((t - sc.start) * .12) * 1.4, 3.4, tall ? 17 : 15.5, 0, tall ? 2 : 2.75, 0);
    const come = seg(t, sc.start - .3, Math.max(.8, last - sc.start), "out"), lock = seg(t, last, .22, "io"), past = seg(t, last, 1.8, "out");
    const gap = d.miss ? lerp(lerp(4.2, 1.1, come), -1.1, past) : lerp(lerp(4.2, 1.1, come), 0, lock), off = d.miss ? 1 : 1 - lock;
    flash.intensity = d.miss ? 0 : t > last + .2 ? 70 * Math.exp(-(t - last - .2) * 5) : 0;
    sides.forEach(q => {
      q.group.position.set(q.way * gap, 2.3 + q.way * .5 * off, q.way * .7 * off); q.group.rotation.z = q.way * .22 * off;
      place(body, q.lab, q.way * Math.max(1.6, Math.abs(gap) + 1), -.15, 1, clamp((t - sc.start - .3) * 3) * (d.miss ? 1 - past : 1));
    });
  } };
});
