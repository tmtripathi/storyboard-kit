"""Storyboard kit: one command from a storyboard file to a video, reel or podcast. Needs only Python itself.

  python kit.py doctor                 what works on this PC, and what to do about the rest
  python kit.py new NAME --format reel start private/NAME.json (formats: wide, short, reel, podcast)
  python kit.py check FILE             find mistakes, text that does not fit, and overlaps (no voices, seconds)
  python kit.py frames FILE            the same, plus a picture of every scene
  python kit.py draft FILE             quick small video with a quick voice
  python kit.py render FILE            the finished MP4 (podcast: audio and transcript; add --video for a waveform video)
  python kit.py studio FOLDER          open an HTML film with an "Export MP4" button on it
  python kit.py export FOLDER          make the MP4 of an HTML film (--draft: quicker, smaller), and the one-file HTML
  python kit.py pack FOLDER            put an HTML film into one .html file that needs nothing else
  python kit.py catalogue              sample pictures of every style and scene; add --voices for sound samples

Options: --engine chatterbox|kokoro|windows|silent   --style NAME   --video   --voices   --open
"""
import argparse, json, os, shutil, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "engine"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from board import FORMATS, PRESETS, TYPES, BoardError, load  # noqa: E402
import page, tools, voice  # noqa: E402

OUTPUT = ROOT / "output"


def open_board(args):
    try:
        board, warnings = load(args.file)
    except BoardError as e:
        problems = str(e).splitlines()
        sys.exit(f"{args.file} needs {len(problems)} fix{'es' * (len(problems) > 1)}:\n" + "\n".join(f"  - {p}" for p in problems))
    if getattr(args, "style", None):
        if args.style not in PRESETS["styles"]:
            sys.exit(f"There is no style {args.style}. Choose from: {', '.join(PRESETS['styles'])}")
        board["style"] = args.style
    for w in warnings:
        print("  note:", w)
    return board


def moments(scenes, extra=True):
    """The times worth looking at: each scene once everything is on screen, and halfway through its build-up."""
    out = []
    for n, s in enumerate(scenes, 1):
        late = max(s["end"] - .55, s["start"] + .5)
        if extra and len(s["at"]) > 2:
            out.append(dict(t=round((s["at"][len(s["at"]) // 2] + .7), 2), scene=n))
        out.append(dict(t=round(late, 2), scene=n))
    return out


def probe(pages, workers=3):
    """Looks at built pages in the browser. Returns one result for each."""
    exe = tools.browser()
    if not exe:
        sys.exit("No browser found. Run  python kit.py doctor.")
    tools.CACHE.mkdir(exist_ok=True)
    job, result = (tools.CACHE / f"probe-{os.getpid()}{end}.json" for end in ("", "-result"))
    job.write_text(json.dumps(dict(browser=str(exe), workers=workers, pages=pages)), encoding="utf-8")
    tools.run([tools.program("node"), ROOT / "engine/probe.mjs", job, result], cwd=ROOT, what="Looking at the page")
    found = json.loads(result.read_text(encoding="utf-8"))
    job.unlink(), result.unlink()
    return found


def sheet(frames, target, columns):
    """Tiles pictures into one contact sheet."""
    listing = tools.CACHE / f"sheet-{os.getpid()}.txt"
    listing.write_text("".join(f"file '{Path(f).resolve().as_posix()}'\nduration 1\n" for f in frames), encoding="utf-8")
    rows = -(-len(frames) // columns)
    width = 480 if columns > 3 else 640
    tools.ffmpeg("-v", "error", "-f", "concat", "-safe", "0", "-i", listing, "-vf", f"scale={width}:-2,tile={columns}x{rows}:padding=8:color=gray", "-frames:v", "1", "-q:v", "3", target)
    listing.unlink()


def prepare(board, name, engine, scale=1.0, folder=None):
    out = folder or OUTPUT / name
    shutil.rmtree(out / "audio", ignore_errors=True)
    (out / "audio").mkdir(parents=True, exist_ok=True)
    return out, page.write_page(board, out, voice.narrate(board, out, engine), name, scale)


def inspect(out, made, pictures):
    shots = out / "frames"
    shutil.rmtree(shots, ignore_errors=True)
    shots.mkdir()
    found = probe([dict(dir=str(out), out=str(shots) if pictures else "", size=made["size"], times=moments(made["scenes"]))])[0]
    if found["problems"]:
        print(f"\n{len(found['problems'])} thing{'s' * (len(found['problems']) > 1)} to fix on screen:")
        [print("  -", p) for p in found["problems"]]
    else:
        print("  every scene checked: nothing cut off, off screen or overlapping")
    small = [str(i + 1) for i, k in enumerate(found.get("shrunk", [])) if k < .8]
    if small:
        print(f"  note: text was made smaller to fit in scene {', '.join(small)}. Fewer words would read better.")
    if pictures and found["frames"]:
        sheet(found["frames"], out / "frames.jpg", 5 if made["size"]["height"] > made["size"]["width"] else 3)
        print(f"  pictures: {out / 'frames.jpg'}")
    return not found["problems"]


def cmd_check(args, pictures=False):
    board, name = open_board(args), Path(args.file).stem
    out, made = prepare(board, name + "-check", "silent")
    print(f"  {len(made['scenes'])} scenes, about {made['total']:.0f} seconds, style {board['style']}")
    good = inspect(out, made, pictures)
    if not pictures:
        shutil.rmtree(out, ignore_errors=True)
    sys.exit(0 if good else 1)


def film(out, target, draft):
    print("  filming", flush=True)
    opts = ["-q", "draft", "-f", "15"] if draft else ["-q", "delivery", "-f", "30"]
    log = tools.run([tools.program("node"), tools.HYPERFRAMES, "render", *opts, "-o", target], cwd=out, what="Filming with HyperFrames")
    (out / "render.log").write_text(log, encoding="utf-8")
    if not target.exists():
        sys.exit(f"HyperFrames finished without a video. See {out / 'render.log'}")


def one_file(folder):
    """The same film as a single .html file, which stays sharp at any size and is much smaller than the video."""
    import pack
    try:
        print(pack.report(pack.pack(folder)))
    except Exception as e:  # the video is made; this copy is extra
        print(f"  note: the one-file HTML was not made: {e}")


def cmd_render(args, draft=False):
    began, board, name = time.time(), open_board(args), Path(args.file).stem
    engine = voice.choose(board, args.engine, draft)
    print(f"  voices: {engine}")
    audio_only = board["format"] == "podcast" and not args.video
    out, made = prepare(board, name + "-draft" * draft, engine, .5 if draft else 1.0)
    title = board.get("title") or name.replace("-", " ").replace("_", " ").capitalize()
    page.transcript(made, out, name, title)
    if board["format"] == "podcast":
        if engine == "silent":
            sys.exit("A podcast needs a voice engine. Run  python kit.py doctor.")
        tools.ffmpeg("-v", "error", "-i", out / "audio/mix.wav", "-c:a", "aac", "-b:a", "128k", "-metadata", f"title={title}", out / f"{name}.m4a")
        print(f"  audio: {out / (name + '.m4a')}  ({made['total'] / 60:.1f} minutes)\n  transcript: {out / (name + '-transcript.md')}")
    if not audio_only:
        if not inspect(out, made, True) and not draft:
            sys.exit("\nStopped before filming. Fix the points above and run it again; the voices are kept, so it will be quicker.")
        target = out / f"{name}{'-draft' * draft}.mp4"
        film(out, target, draft)
        print(f"  video: {target}  ({made['total']:.0f} seconds)")
        if not draft:
            one_file(out)
        if args.open and os.name == "nt":
            os.startfile(target)
    print(f"  done in {time.time() - began:.0f} seconds")


STARTERS = {
    "wide": {"format": "wide", "style": "corporate", "brand": "BAT", "badge": "Fictional, for illustration", "scenes": [
        {"type": "title", "title": "The question your audience has", "sub": "Who this is for", "narration": [{"voice": "me", "tone": "warm", "text": "Open with the question your audience has."}]},
        {"type": "flow", "title": "How it works", "steps": ["First", "Next", "Last"], "narration": [{"voice": "bf_emma", "tone": "neutral", "text": "First this happens, next comes that, and last we check it."}]},
        {"type": "statement", "text": "The one thing to remember.", "narration": [{"voice": "me", "tone": "confident", "text": "Close with the one thing to remember."}]}]},
    "podcast": {"format": "podcast", "style": "boardroom", "brand": "BAT", "badge": "AI voices. Fictional, for illustration", "speakers": {"me": "Host", "bf_emma": "Emma"}, "scenes": [
        {"title": "Why this matters", "narration": [{"voice": "me", "tone": "warm", "text": "Today, one question. Why does this matter?"}, {"voice": "bf_emma", "tone": "neutral", "text": "Because it happens every day, and most people never see it."}]}]}}
STARTERS["reel"] = dict(STARTERS["wide"], format="reel", style="playful")
STARTERS["short"] = dict(STARTERS["wide"], format="short")


def cmd_new(args):
    target = ROOT / "private" / f"{Path(args.name).stem}.json"  # git ignores this folder, so real work is never published
    if target.exists():
        sys.exit(f"{target} already exists. Choose another name.")
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(STARTERS[args.format], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Created {target}\nEdit it, then run:  python kit.py frames private/{target.name}")


def cmd_catalogue(args):
    """Pictures of every scene type in one style, every style on four scenes, and (with --voices) every tone and voice."""
    out = OUTPUT / "catalogue"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True, exist_ok=True)
    samples, _ = load(ROOT / "storyboards/samples.json")
    every = [s for s in samples["scenes"] if s["type"] != "custom"]
    pick = [s for s in every if s["type"] in ("title", "points", "bars", "decision", "timeline")]
    plan = [("scenes", "corporate", "wide", every), ("scenes in a reel", "playful", "reel", every)] + [(f"style: {n}", n, "wide", pick) for n in PRESETS["styles"]]
    pages, parts = [], []
    for i, (label, style, fmt, scenes) in enumerate(plan):
        board = json.loads(json.dumps(dict(samples, style=style, format=fmt, scenes=scenes)))
        folder = out / f"page-{i}"
        _, made = prepare(board, f"page-{i}", "silent", folder=folder)
        (folder / "frames").mkdir()
        pages.append(dict(dir=str(folder), out=str(folder / "frames"), size=made["size"], times=moments(made["scenes"], False)))
    for i, (found, (label, style, fmt, scenes)) in enumerate(zip(probe(pages), plan)):
        sheet(found["frames"], out / f"sheet-{i}.jpg", 5 if fmt == "reel" or label.startswith("style") else 3)
        names = ", ".join(s["type"] for s in scenes)
        about = PRESETS["styles"][style]
        note = f"{about['look']}. Movement: {about['motion']}. Best for {about['best_for']}." if label.startswith("style") else names
        parts.append(f"<h2>{label}</h2><p>{note}</p><img src='sheet-{i}.jpg'>")
        [print(f"  {label}: {p}") for p in found["problems"]]
        shutil.rmtree(out / f"page-{i}")
    if args.voices:
        engine, line = voice.choose({}, args.engine), "Your assets are protected, every single day."
        board = dict(style="corporate", format="wide", scenes=[dict(type="talk", narration=[dict(text=line, voice="af_heart", tone=t)]) for t in PRESETS["tones"]]
                     + [dict(type="talk", narration=[dict(text=line, voice=v, tone="neutral")]) for v in PRESETS["voices"]])
        spoken = voice.narrate(board, out, engine)
        names = [f"tone {t}: {x['use']}" for t, x in PRESETS["tones"].items()] + [f"voice {v}: {x['label']}" for v, x in PRESETS["voices"].items()]
        parts.append(f"<h2>Tones and voices</h2><p>Spoken by {engine}.{'' if engine == 'chatterbox' else ' Only chatterbox can change tone or copy your voice.'}</p>"
                     + "".join(f"<p>{n}<br><audio controls src='audio/{s[0]['wav'].name}'></audio></p>" for n, s in zip(names, spoken)))
    (out / "index.html").write_text("<!doctype html><meta charset='utf-8'><title>Catalogue</title><style>body{font:18px system-ui;margin:40px;max-width:1500px}img{max-width:100%}</style><h1>Catalogue</h1>" + "".join(parts), encoding="utf-8")
    print(f"  open {out / 'index.html'}")


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "help"):
        print(__doc__)
        return
    p = argparse.ArgumentParser(add_help=False, usage="python kit.py help")
    p.add_argument("command", choices=["doctor", "new", "check", "frames", "draft", "render", "catalogue", "studio", "export", "pack"])
    p.add_argument("file", nargs="?")
    p.add_argument("--format", choices=list(FORMATS), default="wide")
    p.add_argument("--engine", choices=["chatterbox", "kokoro", "windows", "silent"])
    p.add_argument("--style")
    p.add_argument("--draft", action="store_true")
    p.add_argument("--seconds", type=float)  # export only the start, to try it out
    for flag in ("--video", "--voices", "--open"):
        p.add_argument(flag, action="store_true")
    args = p.parse_args()
    if args.command == "doctor":
        sys.exit(0 if tools.doctor() else 1)
    if args.command == "catalogue":
        return cmd_catalogue(args)
    if not args.file:
        sys.exit(f"Add a {'name' if args.command == 'new' else 'storyboard file'}, for example:  python kit.py {args.command} {'my-topic' if args.command == 'new' else 'storyboards/example.json'}")
    if args.command == "pack":
        import pack
        try:
            made = pack.pack(args.file)
        except ValueError as e:
            sys.exit(str(e))
        print(pack.report(made))
        sys.exit(1 if made["problems"] else 0)
    if args.command in ("studio", "export"):
        import export  # needs the kit's node_modules (setup.ps1)
        try:
            if args.command == "studio":
                return export.studio(args.file)
            made = export.export(args.file, draft=args.draft, seconds=args.seconds, progress=lambda m: print(" ", m, flush=True))
        except ValueError as e:
            sys.exit(str(e))
        print(f"  video: {made['video']}  ({made['seconds']} seconds, {made['mb']} MB)\n  for WhatsApp: {made['share']}  ({made['share_mb']} MB)")
        if made["silent"]:
            print("  note: the video has no sound")
        if made.get("page"):
            print(made["page"])
        return
    args.name = args.file
    {"new": cmd_new, "check": cmd_check, "frames": lambda a: cmd_check(a, True), "draft": lambda a: cmd_render(a, True), "render": cmd_render}[args.command](args)


if __name__ == "__main__":
    main()
