"""Turns an HTML film into an MP4 and a one-file HTML to share, and serves a film with an "Export MP4" button on it."""
import array, json, os, shutil, subprocess, sys, threading, time, webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import tools
from timing import read, write

RATE = 48000
BUTTON = Path(__file__).resolve().parent / "web/export-button.js"
SHARE_MB = 60  # a phone-friendly copy is kept under this


def film_page(target):
    """(folder, page name) for a film folder or an .html file."""
    target = Path(target).resolve()
    folder, page = (target, "index.html") if target.is_dir() else (target.parent, target.name)
    if not (folder / page).is_file() or not page.lower().endswith(".html"):
        raise ValueError(f"No HTML film at {target}. Give its folder or its .html file.")
    return folder, page


def soundtrack(folder, audio, seconds, work):
    """Lays every recording at its time on one track. Returns the wav, or None if there is no sound."""
    track = array.array("h", bytes(int(seconds * RATE) * 2))
    placed = 0
    for n, clip in enumerate(audio):
        source = (folder / clip["src"]).resolve()
        at = int(max(0, clip["at"]) * RATE)
        if not source.is_relative_to(folder) or not source.is_file() or at >= len(track):
            continue
        plain = work / f"clip-{n}.wav"
        tools.ffmpeg("-v", "error", "-i", source, "-ac", "1", "-ar", str(RATE), "-c:a", "pcm_s16le", plain)
        samples, _ = read(plain)
        samples = samples[:len(track) - at]
        for i, value in enumerate(samples):
            track[at + i] = max(-32768, min(32767, track[at + i] + value))
        plain.unlink()
        placed += 1
    if not placed:
        return None
    raw = work / "sound.wav"
    write(raw, track, RATE)
    return raw


def export(target, out=None, fps=30, draft=False, storage=None, seconds=None, progress=print):
    """Writes <folder>/export/<name>.mp4 and a smaller -share copy. Returns their paths."""
    folder, page = film_page(target)
    browser = tools.browser()
    if not browser:
        raise ValueError("No browser found. Run  python kit.py doctor.")
    if draft:
        fps = min(fps, 15)
    name = folder.name if page == "index.html" else Path(page).stem
    out = Path(out).resolve() if out else folder / "export" / f"{name}{'-draft' * draft}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    work = out.parent / f".work-{os.getpid()}"
    work.mkdir(exist_ok=True)
    began = time.time()
    try:
        job = dict(browser=str(browser), ffmpeg=str(tools.program("ffmpeg")), folder=str(folder), page=page,
                   video=str(work / "picture.mp4"), info=str(work / "info.json"), fps=fps,
                   scale=2 / 3 if draft else 1, storage=storage or {}, seconds=seconds)
        (work / "job.json").write_text(json.dumps(job), encoding="utf-8")
        drawer = subprocess.Popen([str(tools.program("node")), str(tools.ROOT / "engine/export.mjs"), str(work / "job.json")],
                                  cwd=tools.ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                  encoding="utf-8", errors="replace")
        for line in drawer.stdout:
            if line.startswith("frame "):
                done, total = map(int, line.split()[1:3])
                left = (time.time() - began) / max(done, 1) * (total - done) if done else None
                progress(f"drawing {done * 100 // total}%" + (f", about {left / 60:.0f} min left" if left and done > fps * 5 else ""))
        errors = drawer.stderr.read()
        if drawer.wait():
            raise ValueError(errors.strip()[-800:] or "The film could not be drawn")
        info = json.loads((work / "info.json").read_text(encoding="utf-8"))
        progress("adding the sound")
        sound = soundtrack(folder, info["audio"], info["duration"], work)
        if sound:
            tools.ffmpeg("-v", "error", "-y", "-i", work / "picture.mp4", "-i", sound, "-c:v", "copy",
                         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(RATE), "-c:a", "aac", "-b:a", "160k",
                         "-shortest", "-movflags", "+faststart", out)
        else:
            tools.ffmpeg("-v", "error", "-y", "-i", work / "picture.mp4", "-c", "copy", "-movflags", "+faststart", out)
        # The copy for messaging apps: 720p, with the bit rate capped so the file stays small.
        share = out.with_name(out.stem + "-share.mp4")
        ceiling = int(min(2500, SHARE_MB * 8000 / max(info["duration"], 1) - 128))
        progress("making the copy for WhatsApp")
        tools.ffmpeg("-v", "error", "-y", "-i", out, "-vf", "scale=-2:720", "-c:v", "libx264", "-preset", "medium",
                     "-crf", "26", "-maxrate", f"{ceiling}k", "-bufsize", f"{ceiling * 2}k", "-pix_fmt", "yuv420p",
                     "-c:a", "aac", "-b:a", "112k", "-movflags", "+faststart", share)
        made = dict(video=str(out), share=str(share), seconds=round(info["duration"]), silent=not sound,
                    missing=info.get("missing", 0), errors=info.get("errors", []),
                    mb=round(out.stat().st_size / 1e6, 1), share_mb=round(share.stat().st_size / 1e6, 1))
        if not seconds and not draft:  # every finished film also comes as one HTML file
            progress("putting the film into one HTML file")
            try:
                import pack
                one = pack.pack(folder / page)
                made.update(page=pack.report(one), one_file=one["page"], one_mb=one["mb"], one_problems=one["problems"] or [])
            except Exception as error:  # the video is made; this copy is extra
                made.update(page=f"  note: the one-file HTML was not made: {error}")
        return made
    finally:
        shutil.rmtree(work, ignore_errors=True)


class Studio(SimpleHTTPRequestHandler):
    """Serves one film folder to this computer only, and runs the export its button asks for."""

    def __init__(self, page, job, *args, **kwargs):
        self.page, self.job = page, job
        super().__init__(*args, **kwargs)

    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _ours(self):
        port = self.server.server_address[1]
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def _send(self, body, kind="application/json", status=200):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self._ours():
            return self.send_error(403)
        path = self.path.split("?")[0]
        if path == "/kit/status":
            return self._send(self.job)
        if path == "/kit/export-button.js":
            return self._send(BUTTON.read_bytes(), "text/javascript")
        if path in ("/", "/" + self.page):
            text = (Path(self.directory) / self.page).read_text(encoding="utf-8")
            if "export-button.js" not in text:  # any film gets the button, without being changed
                text = text.replace("</body>", '<script src="/kit/export-button.js"></script></body>')
            return self._send(text.encode("utf-8"), "text/html; charset=utf-8")
        return super().do_GET()

    def do_POST(self):
        # The header stops other web pages from starting an export.
        if not self._ours() or self.headers.get("X-Kit") != "1" or self.path != "/kit/export":
            return self.send_error(403)
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            storage = {str(k): str(v) for k, v in body.get("storage", {}).items()}
        except (ValueError, AttributeError):
            return self.send_error(400)
        if self.job.get("running"):
            return self._send({"error": "An export is already running"}, status=409)
        self.job.clear()
        self.job.update(running=True, message="starting")

        def run(folder=Path(self.directory) / self.page):
            try:
                result = export(folder, storage=storage, progress=lambda m: self.job.update(message=m))
                self.job.update(running=False, message="done", result=result)
            except Exception as error:
                self.job.update(running=False, message="failed", error=str(error))

        threading.Thread(target=run, daemon=True).start()
        self._send({"ok": True})


def studio(target, port=8790, open_browser=True):
    folder, page = film_page(target)
    handler = partial(Studio, page, {}, directory=str(folder))
    for number in range(port, port + 20):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", number), handler)
            break
        except OSError:
            continue
    else:
        sys.exit("No free port found")
    url = f"http://127.0.0.1:{server.server_address[1]}/{page}"
    print(f"Studio for {folder}\n  {url}\nUse the Export MP4 button on the page. Close this window when you have finished.")
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
