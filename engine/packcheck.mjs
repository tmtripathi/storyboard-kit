// Opens a packed film by itself and says what it still needs from outside, and what will not load.
// pack.py runs this. Prints one line: a JSON list of problems.
import fs from "node:fs";
import puppeteer from "puppeteer-core";

const job = JSON.parse(fs.readFileSync(process.argv[2], "utf8")); // { browser, page }
const start = () => puppeteer.launch({ executablePath: job.browser, headless: true, protocolTimeout: 600000,
  args: ["--mute-audio", "--enable-gpu", "--ignore-gpu-blocklist", "--use-angle=d3d11"] });
const browser = await start().catch(async () => { await new Promise(ok => setTimeout(ok, 3000)); return start(); });
const problems = new Set();
try {
  const page = await browser.newPage();
  const inside = u => u === job.page || u.startsWith("data:") || u.startsWith("blob:") || u.startsWith(job.page + "#");
  page.on("request", r => { if (!inside(r.url())) problems.add("asks for something outside the file: " + r.url().slice(-120)); });
  page.on("pageerror", e => problems.add("script error: " + e.message.slice(0, 200)));
  page.on("console", m => { if (m.type() === "error") problems.add("console: " + m.text().slice(0, 200)); });
  await page.setViewport({ width: 1280, height: 720 });
  await page.goto(job.page, { waitUntil: "load", timeout: 120000 });
  await new Promise(ok => setTimeout(ok, 1500));
  const found = await page.evaluate(async () => {
    const bad = [], held = window.KIT_ASSETS || {};
    const loads = (el, ok, src) => new Promise(done => {
      let timer = null, over = false;
      const end = fine => { if (over) return; over = true; clearTimeout(timer); if (!fine) bad.push("will not load: " + src); done(); };
      el.addEventListener(ok, () => end(true), { once: true }); el.addEventListener("error", () => end(false), { once: true });
      timer = setTimeout(() => end(false), 10000); el.src = src;
    });
    for (const key in held) {
      if (/\.(mp3|wav|m4a|aac|ogg|mp4|webm)$/i.test(key)) { const a = new Audio(); a.preload = "metadata"; await loads(a, "loadedmetadata", key); }
      else if (/\.(png|jpe?g|gif|webp|svg)$/i.test(key)) await loads(new Image(), "load", key);
    }
    // Draw moments right through the film, so that a scene which needs a missing file shows itself.
    if (window.KitReady) await window.KitReady;
    const film = window.KitFilm || (window.Kit && window.DATA && { prepare: () => ({ duration: window.DATA.total }), frame: t => window.Kit.draw(t) });
    if (film) {
      const made = await film.prepare();
      for (const clip of made.audio || []) if (!held[clip.src] && !clip.src.startsWith("data:")) bad.push("a recording is not inside: " + clip.src);
      for (let i = 0; i < 60; i++) { await film.frame(made.duration * (i + .5) / 60); await new Promise(ok => requestAnimationFrame(ok)); }
    }
    return bad;
  });
  found.forEach(p => problems.add(p));
} finally {
  await browser.close();
}
console.log(JSON.stringify([...problems]));
