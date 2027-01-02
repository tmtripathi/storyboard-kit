// Opens a built page in the local browser, saves frames, and looks for text that is cut off, off screen or overlapping.
// HyperFrames' own check lets some cut-off content through, so kit.py always runs this one first.
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import puppeteer from "puppeteer-core";

const job = JSON.parse(fs.readFileSync(process.argv[2], "utf8")); // { browser, pages: [{ dir, times, out }] }
const KIND = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".woff2": "font/woff2", ".wav": "audio/wav", ".json": "application/json" };
const roots = job.pages.map(p => path.resolve(p.dir));
const server = http.createServer((q, r) => {
  const [, n, ...rest] = decodeURIComponent(q.url.split("?")[0]).split("/"), root = roots[+n], file = root && path.resolve(root, rest.join("/") || "index.html");
  if (!file || !file.startsWith(root + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { "content-type": KIND[path.extname(file)] || "application/octet-stream" }); fs.createReadStream(file).pipe(r);
});
await new Promise(ok => server.listen(0, "127.0.0.1", ok));
const base = `http://127.0.0.1:${server.address().port}`;

const audit = () => {
  const found = [], shown = [], root = document.getElementById("root").getBoundingClientRect();
  const alpha = n => { let a = 1; for (let e = n; e && e.nodeType === 1; e = e.parentElement) { const c = getComputedStyle(e); if (c.visibility === "hidden" || c.display === "none") return 0; a *= +c.opacity; if (e.style.clipPath.startsWith("inset")) a = 0; } return a; };
  const walk = document.createTreeWalker(document.getElementById("stage"), NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const node = walk.currentNode, text = node.textContent.trim(), p = node.parentElement;
    if (!text || p.closest(".stamp") || alpha(p) < .6) continue;
    const range = document.createRange(); range.selectNodeContents(node);
    for (const r of range.getClientRects()) if (r.width > 2) shown.push({ text: text.slice(0, 50), r, p, group: p.closest(".item,.node,.leaf,.pill,.ask,.panel,.tr,.event,.tag,header,.huge,#mark,#captions,.bar,.runner,.row,.source") || p });
  }
  const s = window.DATA.scale;
  for (const { text, r, p } of shown) {
    if (r.left < root.left - 1 || r.right > root.right + 1 || r.top < root.top - 1 || r.bottom > root.bottom + 1) found.push(`"${text}" runs off the screen`);
    const size = parseFloat(getComputedStyle(p).fontSize); if (size < 21.9 && !p.closest("svg")) found.push(`"${text}" is only ${Math.round(size)} px high, too small to read`);
    const card = p.closest(".item,.node,.leaf,.pill,.ask,.panel,.verdict,.tag"); if (!card) continue; // text may not run into the padding of its own box
    const c = card.getBoundingClientRect(), css = getComputedStyle(card);
    if (r.left < c.left + parseFloat(css.paddingLeft) * s / 2 - 2 || r.right > c.right - parseFloat(css.paddingRight) * s / 2 + 2) found.push(`"${text}" touches the edge of its box`);
  }
  for (let i = 0; i < shown.length; i++) for (let j = i + 1; j < shown.length; j++) {
    const a = shown[i], b = shown[j]; if (a.group === b.group && a.group !== document.body && !a.group.matches("svg")) continue;
    const w = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left), h = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
    if (w > 6 * s && h > Math.min(a.r.height, b.r.height) * .3) found.push(`"${a.text}" overlaps "${b.text}"`);
  }
  return [...new Set(found)];
};

const results = new Array(job.pages.length);
const ARGS = ["--force-device-scale-factor=1", "--hide-scrollbars", "--mute-audio", "--no-first-run", "--disable-extensions", "--disable-background-networking", "--disable-component-update", "--disable-sync", "--ignore-gpu-blocklist"];
const look = async (browser, n) => {
  const p = job.pages[n], tab = (await browser.pages())[0] || await browser.newPage(), errors = [], out = results[n] = { dir: p.dir, problems: [], frames: [] };
  tab.on("pageerror", e => errors.push(String(e.message || e).split("\n")[0]));
  tab.on("console", m => { if (m.type() === "error" && !/favicon|404/.test(m.text())) errors.push(m.text().slice(0, 200)); });
  await tab.setRequestInterception(true); // nothing may come from the web
  tab.on("request", r => { if (r.url().startsWith(base) || /^(data|blob|about):/.test(r.url())) r.continue(); else { errors.push(`the page tried to load ${r.url().slice(0, 120)} from the web`); r.abort(); } });
  try {
    await tab.setViewport(p.size);
    await tab.goto(`${base}/${n}/index.html`, { waitUntil: "load", timeout: 30000 });
    out.problems.push(...await tab.evaluate(async () => (await window.KitReady).map(p => `Scene ${p.scene}: ${p.text}`)));
    out.shrunk = await tab.evaluate(() => Kit.scenes.map(s => +s.k.toFixed(2)));
    for (const { t, scene } of p.times) {
      await tab.evaluate(x => Kit.draw(x), t);
      out.problems.push(...(await tab.evaluate(audit)).map(x => `Scene ${scene} at ${t.toFixed(1)} s: ${x}`));
      if (p.out) { const f = path.join(p.out, `scene-${String(scene).padStart(2, "0")}-at-${t.toFixed(1)}s.jpg`); await tab.screenshot({ path: f, type: "jpeg", quality: 88 }); out.frames.push(f); }
    }
  } catch (e) { errors.push(`the page stopped: ${String(e.message || e).split("\n")[0]}`); }
  out.problems.push(...new Set(errors));
};
const open = async () => { // Edge sometimes gives up when another copy starts at the same moment, so try again with a fresh profile
  for (let attempt = 1; ; attempt++) {
    try { return await puppeteer.launch({ executablePath: job.browser, headless: true, args: ARGS, protocolTimeout: 30000 }); }
    catch (e) {
      if (attempt === 5) { console.error(`The browser did not start after 5 tries: ${String(e.message).split("\n")[0]}`); process.exit(1); }
      if (job.log) console.error(`browser start ${attempt} failed`);
      await new Promise(ok => setTimeout(ok, 500 * attempt + 100 * (process.pid % 10)));
    }
  }
};
let next = 0;
await Promise.all(Array.from({ length: Math.min(job.workers || 2, job.pages.length) }, async () => {
  while (next < job.pages.length) { // a browser of its own for each page: tabs that share one hold each other up
    const n = next++, browser = await open();
    try { await look(browser, n); } finally { await browser.close(); }
  }
}));
server.close();
fs.writeFileSync(process.argv[3], JSON.stringify(results));
