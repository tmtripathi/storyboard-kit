"""Finds the programs and models on this PC, and keeps every one of them offline."""
import json, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "kit.config.json"  # optional and local: see kit.config.example.json
SETTINGS = json.loads(CONFIG.read_text(encoding="utf-8-sig")) if CONFIG.exists() else {}
CACHE = ROOT / "cache"
HYPERFRAMES = ROOT / "node_modules/hyperframes/bin/hyperframes.mjs"
WINDOWS = os.name == "nt"


def first(*paths):
    return next((Path(p) for p in paths if p and Path(p).exists()), None)


def program(name):
    return SETTINGS.get(name) or shutil.which(name)


def venv_python(folder):
    return first(ROOT / folder / "Scripts/python.exe", ROOT / folder / "bin/python")


def browser():
    """Any Chromium browser will do. Microsoft Edge is on every Windows PC, so nothing has to be downloaded."""
    pf = [os.environ.get(k, "") for k in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")]
    cached = sorted((Path.home() / ".cache/hyperframes/chrome").glob("**/chrome-headless-shell.exe")) if WINDOWS else []
    return first(SETTINGS.get("browser"), os.environ.get("HYPERFRAMES_BROWSER_PATH"),
                 *(f"{p}/Microsoft/Edge/Application/msedge.exe" for p in pf if p),
                 *(f"{p}/Google/Chrome/Application/chrome.exe" for p in pf if p), *cached,
                 shutil.which("chromium"), shutil.which("google-chrome"), shutil.which("microsoft-edge"))


def kokoro_files():
    for d in (Path(SETTINGS.get("kokoro_models") or ROOT / "models/kokoro"), Path.home() / ".cache/hyperframes/tts"):
        for model, voices in ((d / "kokoro-v1.0.onnx", d / "voices-v1.0.bin"), (d / "models/kokoro-v1.0.onnx", d / "voices/voices-v1.0.bin")):
            if model.exists() and voices.exists():
                return model, voices
    return None


def chatterbox_files():
    need = ("ve.safetensors", "t3_cfg.safetensors", "s3gen.safetensors", "tokenizer.json", "conds.pt")
    hub = Path(os.environ.get("HF_HOME", Path.home() / ".cache/huggingface")) / "hub/models--ResembleAI--chatterbox/snapshots"
    for d in [Path(SETTINGS.get("chatterbox_models") or ROOT / "models/chatterbox"), *(hub.glob("*") if hub.exists() else [])]:
        if all((d / f).exists() for f in need):
            return d
    return None


def env():
    """Tracking and update checks off, no model downloads, and HyperFrames' project history kept inside this folder."""
    e = dict(os.environ, DO_NOT_TRACK="1", HYPERFRAMES_NO_TELEMETRY="1", HYPERFRAMES_NO_UPDATE_CHECK="1",
             HYPERFRAMES_HISTORY_ROOT=str(CACHE / "history"), HYPERFRAMES_FONT_CACHE_DIR=str(CACHE / "fonts"),
             HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", HF_HUB_DISABLE_PROGRESS_BARS="1", TQDM_DISABLE="1", GRADIO_ANALYTICS_ENABLED="False",
             PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    if browser():
        e["HYPERFRAMES_BROWSER_PATH"] = str(browser())
    for name in ("ffmpeg", "ffprobe"):
        if SETTINGS.get(name):
            e[f"HYPERFRAMES_{name.upper()}_PATH"] = SETTINGS[name]
    return e


def run(cmd, cwd=None, show=False, what=""):
    """Runs a program. On failure, says what failed and shows the end of its output."""
    p = subprocess.run([str(c) for c in cmd], cwd=cwd, env=env(), text=True, encoding="utf-8", errors="replace",
                       stdout=None if show else subprocess.PIPE, stderr=None if show else subprocess.STDOUT)
    if p.returncode:
        tail = "\n".join((p.stdout or "").strip().splitlines()[-12:])
        sys.exit(f"\n{what or Path(str(cmd[0])).name} failed.\n{tail}\nRun  python kit.py doctor  to check the setup.")
    return p.stdout or ""


def ffmpeg(*args):
    exe = program("ffmpeg")
    if not exe:
        sys.exit("FFmpeg was not found. Install it, or put its path in kit.config.json as \"ffmpeg\".")
    return run([exe, "-hide_banner", "-nostdin", "-y", *args], what="FFmpeg")


def doctor():
    """Prints what works on this PC and what to do about the rest. Returns True when a video can be made."""
    def version(exe, *args):
        try:
            return subprocess.run([str(exe), *args], capture_output=True, text=True, timeout=20).stdout.split("\n")[0][:60]
        except Exception:
            return "found"
    rows, node, ff = [], program("node"), program("ffmpeg")
    rows.append(("must", "Python 3.10+", sys.version.split()[0] if sys.version_info >= (3, 10) else None, "install Python 3.10 or newer"))
    rows.append(("must", "Node.js 22+", version(node, "--version") if node else None, "ask IT for Node.js 22 or newer"))
    rows.append(("must", "FFmpeg", version(ff, "-version") if ff else None, "ask IT for FFmpeg, or set \"ffmpeg\" in kit.config.json"))
    x264 = ff and "libx264" in subprocess.run([ff, "-hide_banner", "-encoders"], capture_output=True, text=True, errors="replace").stdout
    rows.append(("must", "FFmpeg can write MP4 (libx264)", "yes" if x264 else None, "ask for a \"full\" or \"essentials\" FFmpeg build: LGPL-only builds leave libx264 out"))
    rows.append(("must", "HyperFrames", "installed" if HYPERFRAMES.exists() else None, "run setup.ps1 (or: npm ci)"))
    rows.append(("must", "three.js", "installed" if (ROOT / "node_modules/three/build/three.module.js").exists() else None, "run setup.ps1 (or: npm ci)"))
    rows.append(("must", "Browser", str(browser()) if browser() else None, "Microsoft Edge is enough; or set \"browser\" in kit.config.json"))
    from voice import available
    ok = available()
    mine = first(*(ROOT / f"my-voice/me.{x}" for x in ("wav", "m4a", "mp3", "flac")))
    rows.append(("voice", "Chatterbox (tones, your voice)", "ready" if ok["chatterbox"] else None, "setup.ps1 -Voices expressive, and guides/voices.md for the model files"))
    rows.append(("voice", "Kokoro (clear, one tone)", "ready" if ok["kokoro"] else None, "setup.ps1 -Voices kokoro, and guides/voices.md for the model files"))
    rows.append(("voice", "Windows voices (robotic)", "ready" if ok["windows"] else None, "only on Windows"))
    rows.append(("voice", "Your recording", mine.name if mine else None, "optional: my-voice/READ_THIS_ALOUD.txt"))
    for kind, name, got, fix in rows:
        print(f"  {'ok     ' if got else 'MISSING' if kind == 'must' else 'not set'}  {name:32} {got or '-> ' + fix}")
    ready = all(got for kind, _, got, _ in rows if kind == "must")
    print("\nReady to make videos." if ready else "\nFix the lines marked MISSING first.")
    print(f"Narration will use: {next((k for k in ('chatterbox', 'kokoro', 'windows') if ok[k]), 'silent')}")
    return ready
