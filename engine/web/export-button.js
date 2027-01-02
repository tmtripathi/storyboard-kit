/* "Export MP4" on an HTML film. It works when the film is opened through  python kit.py studio <folder>;
   opened straight from disk, a page cannot start programs, so the button says what to double-click. */
(() => {
"use strict";
const button = document.createElement("button"), note = document.createElement("div");
button.textContent = "Export MP4";
button.style.cssText = "position:fixed;top:14px;right:16px;z-index:50;padding:8px 16px;border-radius:8px;border:1px solid #f6b13d;background:#10161bd9;color:#f2eee4;font:600 14px system-ui;cursor:pointer";
note.style.cssText = "position:fixed;top:58px;right:16px;z-index:50;max-width:340px;padding:12px 14px;border-radius:8px;border:1px solid #ffffff33;background:#10161bf2;color:#f2eee4;font:14px/1.45 system-ui;white-space:pre-line;display:none";
const say = text => { note.textContent = text; note.style.display = text ? "block" : "none"; };
const served = location.protocol === "http:" && ["127.0.0.1", "localhost"].includes(location.hostname);

async function watch() {
  const state = await (await fetch("/kit/status", { cache: "no-store" })).json();
  if (state.running) { say(`Making the video: ${state.message}\nKeep the studio window open.`); return setTimeout(watch, 2000); }
  button.disabled = false;
  if (state.error) return say("Export failed: " + state.error);
  const r = state.result;
  if (r) say(`Done.\n${r.video} (${r.mb} MB)\nFor WhatsApp: ${r.share} (${r.share_mb} MB)` +
    (r.one_file ? `\nOne HTML file, for a computer: ${r.one_file} (${r.one_mb} MB)` : "") +
    (r.one_problems && r.one_problems.length ? "\nThe HTML file has problems: run python kit.py pack on this folder." : "") +
    (r.silent ? "\nThe video has no sound." : "") + (r.missing ? `\n${r.missing} lines have no recording and are silent.` : ""));
}

button.onclick = async event => {
  event.stopPropagation();
  if (!served) return say("To export, close this and double-click studio.cmd in the film's folder.\n(Or run: python kit.py studio <film folder>)\nThen press Export MP4 there.\nWords changed only in the edit panel stay in this window: use Download script.js first.");
  button.disabled = true;
  say("Starting the export...");
  const storage = {};
  try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); storage[k] = localStorage.getItem(k); } } catch (e) { /* private window */ }
  const response = await fetch("/kit/export", { method: "POST", headers: { "X-Kit": "1", "Content-Type": "application/json" }, body: JSON.stringify({ storage }) });
  if (!response.ok && response.status !== 409) { button.disabled = false; return say("The studio would not start the export."); }
  watch();
};
note.onclick = () => say("");
document.body.append(button, note);
if (served) fetch("/kit/status").then(r => r.json()).then(s => s.running && (button.disabled = true, watch())).catch(() => {});
})();
