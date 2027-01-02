/* Play, pause and scene buttons for a page built from a storyboard, so the one-file copy can be watched.
   With a voice, the picture follows the sound. pack.py adds this; filming never sees it. */
window.KitReady.then(() => {
"use strict";
const D = window.DATA, root = document.getElementById("root"), voice = document.getElementById("voice");
const style = document.createElement("style"), bar = document.createElement("div");
style.textContent = "html,body{width:100%!important;height:100%!important;margin:0;overflow:hidden;background:#000!important}" +
  "#root{position:absolute!important;transform-origin:0 0}" +
  "#player{position:fixed;left:0;right:0;bottom:0;height:52px;box-sizing:border-box;display:flex;gap:10px;align-items:center;padding:0 16px;background:#111;color:#fff;font:14px system-ui;z-index:9}" +
  "#player button{font:inherit;padding:5px 14px;border-radius:6px;border:1px solid #fff5;background:#222;color:#fff;cursor:pointer}#player input{flex:1}";
bar.id = "player";
bar.innerHTML = '<button>&#8249; Scene</button><button>Play</button><button>Scene &#8250;</button><input type="range" min="0" step="0.05" value="0" aria-label="Position"><span></span><button>Full screen</button>';
document.head.append(style); document.body.append(bar);
const [back, play, forward, full] = bar.querySelectorAll("button"), seek = bar.querySelector("input"), where = bar.querySelector("span");
let t = 0, last = null;
const index = () => Math.max(0, D.scenes.findIndex(s => t < s.end));
const show = next => {
  t = Math.min(Math.max(next, 0), D.total - .01);
  window.Kit.draw(t); seek.value = t; where.textContent = `${index() + 1} / ${D.scenes.length}`;
};
const stop = () => { last = null; play.textContent = "Play"; if (voice) voice.pause(); };
const go = next => { show(next); if (voice) voice.currentTime = t; };
const tick = now => {
  if (last === null) return;
  show(voice && !voice.paused ? voice.currentTime : t + (now - last) / 1000);
  last = now;
  if (t >= D.total - .05 || (voice && voice.ended)) return stop();
  requestAnimationFrame(tick);
};
const toggle = () => {
  if (last !== null) return stop();
  if (t >= D.total - .05) go(0);
  play.textContent = "Pause";
  if (voice) { voice.currentTime = t; voice.play().catch(() => {}); }
  last = performance.now(); requestAnimationFrame(tick);
};
// A scene is settled just before it ends, when everything on it is showing.
const settled = s => Math.max(s.end - .6, s.start);
const jump = step => {
  const i = Math.min(Math.max(index() + step, 0), D.scenes.length - 1), running = last !== null;
  go(running ? D.scenes[i].start : settled(D.scenes[i]));
};
const fit = () => {
  const w = D.width * D.scale, h = D.height * D.scale, k = Math.min(innerWidth / w, (innerHeight - 52) / h);
  root.style.transform = `scale(${k})`;
  root.style.left = `${(innerWidth - w * k) / 2}px`; root.style.top = `${(innerHeight - 52 - h * k) / 2}px`;
};
play.onclick = toggle; back.onclick = () => jump(-1); forward.onclick = () => jump(1);
full.onclick = () => document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
seek.max = D.total; seek.oninput = () => go(Number(seek.value));
addEventListener("keydown", e => {
  if (e.key === "ArrowRight") jump(1); else if (e.key === "ArrowLeft") jump(-1);
  else if (e.key === " ") { e.preventDefault(); toggle(); } else if (e.key === "f") full.click();
});
addEventListener("resize", fit);
fit(); go(settled(D.scenes[0]));
});
