// 3D scene types, drawn with three.js on one shared canvas behind the text. Copy a view here as the pattern for your own.
// A view is { scene, draw(u, t) }: move things and the camera from the time only, and place HTML labels with tag().
import * as THREE from "three";
const { D, W, H, tall, C, look, clamp, lerp, seg, el, fmt, always, scene, scenes } = Kit;
const canvas = document.getElementById("gl");
canvas.width = W; canvas.height = H;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
const camera = new THREE.PerspectiveCamera(tall ? 52 : 34, W / H, .1, 200), views = new Map();
const light = (() => { const c = C.bg1.slice(1).match(/../g).map(x => parseInt(x, 16)); return c[0] + c[1] + c[2] > 420; })();

const environment = (() => { // soft studio strips, so metal has something to reflect
  const s = new THREE.Scene(); s.background = new THREE.Color(light ? 0xbfc4cc : 0x11151c);
  [[-5, 5, 3, 0xffffff, 5], [6, 3, -2, C.accent, 3], [0, 7, -5, C.accent2, 2.5]].forEach(([x, y, z, c, i]) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(4, 2.2), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); });
  return new THREE.PMREMGenerator(renderer).fromScene(s, .04).texture;
})();
const stage = () => {
  const s = new THREE.Scene(); s.environment = environment; s.environmentIntensity = light ? .8 : .55;
  const sun = new THREE.DirectionalLight(0xffffff, light ? 2.2 : 2.6); sun.position.set(-6, 11, 8); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -14, right: 14, top: 12, bottom: -8 }); sun.shadow.radius = 6; s.add(sun);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.ShadowMaterial({ opacity: light ? .18 : .45 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; s.add(floor);
  return s;
};
const matter = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, metalness: .15, roughness: .42, clearcoat: .5, clearcoatRoughness: .3, ...o });
const mesh = (s, geo, mat, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; s.add(m); return m; };
const tag = (body, text, sub, cls = "") => { const d = el(body, "div", "tag " + cls); el(d, "div", "lab", text); if (sub) el(d, "div", "sub", sub); return d; };
const place = (body, node, x, y, z, show = 1) => { const p = new THREE.Vector3(x, y, z).project(camera); node.style.left = (p.x + 1) / 2 * W - body.dataset.x + "px"; node.style.top = (1 - p.y) / 2 * H - body.dataset.y + "px"; node.style.opacity = show; };
const aim = (x, y, z, tx, ty, tz) => { camera.position.set(x, y, z); camera.lookAt(tx, ty, tz); camera.updateMatrixWorld(); };
const add = (name, make) => scene(name, { build(sc, s, body) { body.classList.add("space"); }, after(sc, s, body) { const r = Kit.box(body, document.getElementById("film")); body.dataset.x = r.x; body.dataset.y = r.y; views.set(sc, make(sc, s, body)); } });

/* Columns that rise as they are named. */
add("bars3d", (sc, s, body) => {
  const g = stage(), n = s.values.length, top = Math.max(...s.values) || 1, gap = tall ? 1.75 : 2.6, tall3 = tall ? 6 : 4.6;
  const bars = s.values.map((v, i) => ({ v, h: v / top * tall3, x: (i - (n - 1) / 2) * gap, at: sc.when(i), m: mesh(g, new THREE.BoxGeometry(gap * .62, 1, gap * .62), matter(s.labels[i] === s.highlight ? C.accent2 : C.accent)), num: tag(body, "", "", "bare big"), lab: tag(body, s.labels[i], "", "bare") }));
  bars.forEach(b => { b.lab.style.width = (tall ? 170 : 1500 / n - 24) + "px"; });
  return { scene: g, draw(t) {
    const a = lerp(-.22, .16, (t - sc.start) / (sc.end - sc.start)), far = tall ? 21 : Math.max(17, n * 2.9);
    aim(Math.sin(a) * far, tall ? 5 : 4.6, Math.cos(a) * far, 0, tall ? 2.6 : 1.7, 0);
    bars.forEach(b => { const k = seg(t, b.at, 1), h = Math.max(.02, b.h * k); b.m.scale.y = h; b.m.position.set(b.x, h / 2, 0); b.num.firstChild.textContent = fmt(b.v * k, s.values) + (s.unit || ""); place(body, b.num, b.x, h + .5, 0, clamp((t - b.at) * 4)); place(body, b.lab, b.x, -.35, 1.2, clamp((t - b.at + .3) * 4)); });
  } };
});

/* A token travels through gates. With "stop": 3 it is held at the third gate, which turns to the warning colour. */
add("gates3d", (sc, s, body) => {
  const g = stage(), n = s.steps.length, gap = tall ? 2.4 : 3.5, X = i => (i - (n - 1) / 2) * gap, stop = s.stop ? s.stop - 1 : -1;
  const pos = i => tall ? [0, 0, -X(i) * 1.5] : [X(i), 0, 0];
  const gates = s.steps.map((x, i) => { const d = typeof x === "string" ? { label: x } : x, m = matter(C.accent, { emissive: C.accent, emissiveIntensity: .12 }), [px, , pz] = pos(i); const ring = mesh(g, new THREE.TorusGeometry(1.15, .13, 24, 90), m, px, 1.3, pz); if (!tall) ring.rotation.y = .75 - px * .05; mesh(g, new THREE.CylinderGeometry(.5, .62, .18, 48), matter(C.card), px, .09, pz); return { m, at: sc.when(i), lab: tag(body, d.label, d.note), px, pz }; });
  gates.forEach(q => { q.lab.style.width = (tall ? 330 : Math.min(400, 1560 / n - 30)) + "px"; });
  const token = mesh(g, new THREE.IcosahedronGeometry(.44, 1), matter(C.ink, { flatShading: true, metalness: .4 })), warm = new THREE.Color(C.warn), cool = new THREE.Color(C.accent), done = new THREE.Color(C.ink);
  return { scene: g, draw(t) {
    let p = -1; gates.forEach((q, i) => { if (stop < 0 || i <= stop) p += seg(t, q.at - .1, .8, "io") * (i === stop ? .82 : 1); }); if (stop < 0) p += seg(t, sc.talkEnd - .2, .8, "io") * .6;
    const drift = (t - sc.start) * .12;
    if (tall) aim(4.4 + drift, 8.6, 16.4, 1.1, .6, 0); else aim(-1.4 + drift, 3.3, Math.max(12.5, ((n - 1) * gap + 3.6) * .95), 0, 1.35, 0);
    const held = stop >= 0 && t > gates[stop].at + .6, shake = held ? Math.sin(t * 22) * .05 * Math.exp(-(t - gates[stop].at - .6) * 1.5) : 0;
    token.position.set(tall ? 0 : X(0) + p * gap + shake, 1.3 + Math.sin(t * 2.2) * .06, tall ? -(X(0) + p * gap) * 1.5 : 0); token.rotation.set(t * .7, t * .9, 0);
    gates.forEach((q, i) => { const lit = p >= i - .25, c = i === stop && held ? warm : lit ? cool : cool; q.m.color.copy(c); q.m.emissive.copy(c); q.m.emissiveIntensity = i === stop && held ? .9 : lit ? .55 : .06; if (tall) place(body, q.lab, 3.1, 1.3, q.pz, clamp((t - q.at + .2) * 4)); else place(body, q.lab, q.px, 3.35, 0, clamp((t - q.at + .2) * 4)); q.lab.classList.toggle("bad", i === stop && held); });
  } };
});

/* Two sides weighed against each other. "weight" decides which way it tips; equal weights stay level. */
add("balance3d", (sc, s, body) => {
  const g = stage(), beam = new THREE.Group(), span = tall ? 2.3 : 4.1, wl = s.left.weight ?? 1, wr = s.right.weight ?? 1, lean = clamp((wl - wr) / Math.max(wl, wr, 1e-9), -1, 1) * .2;
  mesh(g, new THREE.CylinderGeometry(.13, .2, 3.4, 32), matter(C.soft), 0, 1.7, 0); mesh(g, new THREE.CylinderGeometry(1.1, 1.3, .22, 64), matter(C.card), 0, .11, 0);
  beam.position.y = 3.4; g.add(beam); beam.add(new THREE.Mesh(new THREE.BoxGeometry(span * 2 + .3, .16, .3), matter(C.soft))); mesh(g, new THREE.SphereGeometry(.26, 32, 24), matter(C.accent), 0, 3.45, 0);
  const sides = [[s.left, -1, C.accent, wl], [s.right, 1, C.accent2, wr]].map(([d, way, color, w], i) => { const pan = new THREE.Group(); g.add(pan); mesh(pan, new THREE.CylinderGeometry(tall ? 1 : 1.35, tall ? .85 : 1.15, .14, 64), matter(C.card)); [-.6, .6].forEach(z => { const r = mesh(pan, new THREE.CylinderGeometry(.018, .018, 1.75, 8), matter(C.soft), 0, .85, z * .5); r.rotation.x = -z * .5; }); const size = .55 + .75 * Math.cbrt(w / Math.max(wl, wr, 1e-9)), cube = mesh(pan, new THREE.BoxGeometry(size, size, size), matter(color), 0, size / 2 + .08, 0); return { way, at: sc.when(i), pan, cube, size, lab: tag(body, d.label, d.value, i ? "two" : "one") }; });
  sides.forEach(q => { q.lab.style.width = (tall ? 380 : 480) + "px"; });
  const word = s.verdict && tag(body, s.verdict, "", "verdict3" + (wl === wr ? "" : " off"));
  return { scene: g, draw(t) {
    const drift = Math.sin((t - sc.start) * .25) * .5; aim(drift * 2, tall ? 4.2 : 3.7, tall ? 15 : 14.8, 0, tall ? 2.35 : 2.3, 0);
    const [a, b] = sides, down = q => seg(t, q.at, .7, "out"), settle = at => { const u = t - at; return u < 0 ? 0 : 1 - Math.exp(-u * 2.2) * Math.cos(u * 6); };
    const angle = .11 * settle(a.at + .45) * (wl ? 1 : 0) + (lean - .11) * settle(b.at + .45); beam.rotation.z = angle;
    sides.forEach(q => { const x = q.way * span * Math.cos(angle), y = 3.4 + q.way * span * Math.sin(angle) - 1.75; q.pan.position.set(x, y, 0); q.cube.position.y = q.size / 2 + .08 + (1 - down(q)) * 5; q.cube.visible = t > q.at; place(body, q.lab, x * (tall ? 1.05 : 1.02), tall ? y - 1.15 : y - .95, .8, clamp((t - q.at) * 4)); });
    if (word) place(body, word, 0, tall ? 5.6 : 4.75, 0, clamp((t - sc.when(2)) * 4));
  } };
});

always.push(t => {
  const live = [...views].filter(([sc]) => sc.live), now = live.find(([sc]) => t >= sc.start && t < sc.end) || live[0];
  if (!now) { canvas.style.visibility = "hidden"; return; }
  const [sc, view] = now, half = look.cutDur / 2, first = sc.n === 1, last = sc.n === scenes.length;
  canvas.style.visibility = "visible"; canvas.style.opacity = Math.min(first ? 1 : clamp((t - sc.start) / half), last ? 1 : clamp((sc.end - t) / half));
  view.draw(t); renderer.render(view.scene, camera);
});
Kit.three = { THREE, stage, matter, mesh, tag, place, aim, camera, add }; // for custom scenes
