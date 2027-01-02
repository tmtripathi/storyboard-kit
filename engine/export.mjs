// Draws an HTML film one frame at a time in the local browser and pipes the frames to FFmpeg (picture only).
// export.py runs this and adds the sound. The page says how to draw itself: see guides/html-films.md.
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { spawn } from "node:child_process";
import puppeteer from "puppeteer-core";

const job = JSON.parse(fs.readFileSync(process.argv[2], "utf8")); // { browser, ffmpeg, folder, page, video, info, fps, scale, storage, seconds }
const KIND = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".woff2": "font/woff2",
  ".wav": "audio/wav", ".mp3": "audio/mpeg", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".svg": "image/svg+xml" };
const root = path.resolve(job.folder);
const server = http.createServer((q, r) => {
  const file = path.resolve(root, decodeURIComponent(q.url.split("?")[0]).slice(1) || job.page);
  if (!file.startsWith(root + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { "content-type": KIND[path.extname(file)] || "application/octet-stream" });
  fs.createReadStream(file).pipe(r);
});
await new Promise(ok => server.listen(0, "127.0.0.1", ok));

const browser = await puppeteer.launch({ executablePath: job.browser, headless: true,
  args: ["--mute-audio", "--hide-scrollbars", "--enable-gpu", "--ignore-gpu-blocklist", "--use-angle=d3d11"] });
let failed = null;
try {
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  // Edits kept by the page (the words changed in an edit panel) are carried into the export.
  await page.evaluateOnNewDocument(saved => { try { for (const k in saved) localStorage.setItem(k, saved[k]); } catch (e) { /* no storage */ } }, job.storage || {});
  await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: job.scale });
  await page.goto(`http://127.0.0.1:${server.address().port}/${job.page}`, { waitUntil: "load" });
  await page.waitForFunction("window.KitFilm || window.KitReady", { timeout: 30000 })
    .catch(() => { throw new Error("This page does not say how to draw itself (window.KitFilm). See guides/html-films.md. " + errors.join("; ")); });

  const info = await page.evaluate(async () => {
    await document.fonts.ready;
    if (!window.KitFilm) { // a page built by the kit from a storyboard
      await window.KitReady;
      const D = window.DATA, voice = document.getElementById("voice");
      window.KitFilm = { width: D.width * D.scale, height: D.height * D.scale, prepare: () => ({ duration: D.total, audio: voice ? [{ src: voice.getAttribute("src"), at: 0 }] : [] }), frame: t => window.Kit.draw(t) };
    }
    const F = window.KitFilm;
    const made = await F.prepare();
    return { width: F.width || 1920, height: F.height || 1080, ...made };
  });
  await page.setViewport({ width: info.width, height: info.height, deviceScaleFactor: job.scale });
  await page.evaluate(() => window.dispatchEvent(new Event("resize")));

  const seconds = Math.min(info.duration, job.seconds || info.duration);
  const total = Math.ceil(seconds * job.fps);
  const encoder = spawn(job.ffmpeg, ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(job.fps), "-i", "-",
    "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2:in_range=pc:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", job.video], { stdio: ["pipe", "ignore", "pipe"] });
  let said = "";
  encoder.stderr.on("data", d => { said += d; });
  const done = new Promise((ok, no) => encoder.on("close", code => code ? no(new Error("FFmpeg: " + said.slice(-600))) : ok()));
  const client = await page.createCDPSession();
  for (let i = 0; i < total; i++) {
    // Two animation frames, so the browser has painted what was just drawn.
    await page.evaluate(async t => { await window.KitFilm.frame(t); await new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(ok))); }, i / job.fps);
    const shot = await client.send("Page.captureScreenshot", { format: "jpeg", quality: 93 });
    if (!encoder.stdin.write(Buffer.from(shot.data, "base64"))) await new Promise(ok => encoder.stdin.once("drain", ok));
    if (i % job.fps === 0) console.log(`frame ${i} ${total}`);
  }
  encoder.stdin.end();
  await done;
  fs.writeFileSync(job.info, JSON.stringify({ ...info, duration: seconds, errors }));
} catch (e) {
  failed = e;
} finally {
  await browser.close();
  server.close();
}
if (failed) { console.error(failed.message); process.exit(1); }
