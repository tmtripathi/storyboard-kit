"""Times the scenes to the narration, mixes the audio and writes the page that HyperFrames films."""
import array, html, json, shutil

from board import FORMATS, PRESETS, labels
from timing import captions, loudness, phrases, place, read, stems, write
from tools import ROOT, ffmpeg

WEB = ROOT / "engine/web"
# lead = silence before the voice, tail = after it, least = shortest scene, cap = longest caption line
PACE = {"wide": dict(lead=.45, tail=.75, least=3.2, cap=84), "short": dict(lead=.3, tail=.45, least=2.4, cap=72),
        "reel": dict(lead=.25, tail=.35, least=2.0, cap=46), "podcast": dict(lead=.35, tail=.45, least=2.0, cap=90)}


def on_screen(scene):
    """Everything a viewer has to read in a scene, for the shortest time it may stay up."""
    skip = {"narration", "type", "module", "data", "highlight", "source", "cues"}
    out = []

    def walk(v):
        if isinstance(v, str):
            out.append(v)
        elif isinstance(v, dict):
            [walk(x) for x in v.values()]
        elif isinstance(v, list):
            [walk(x) for x in v]
    [walk(v) for k, v in scene.items() if k not in skip]
    return " ".join(out)


def schedule(board, spoken):
    pace, t = PACE[board["format"]], 0.0
    scenes, caps, clips = [], [], []
    for n, (scene, lines) in enumerate(zip(board["scenes"], spoken)):
        start, cur, said = t, t + pace["lead"], []
        for i, line in enumerate(lines):
            cur += line["pause"] if i else 0
            said += [(round(cur + s, 2), p) for s, p in zip(line["starts"], line["phrases"])]
            shown = phrases(line["text"])
            starts = line["starts"] if len(shown) == len(line["starts"]) else [line["dur"] * k / len(shown) for k in range(len(shown))]
            caps += captions(shown, [cur + s for s in starts], cur + line["dur"], pace["cap"])
            clips.append(dict(wav=line["wav"], start=cur, dur=line["dur"], voice=line["asked"], text=line["text"], scene=n))
            cur += line["dur"]
        talk_end = cur if lines else start + pace["lead"]
        reading = 1.0 + len(on_screen(scene).split()) / (3.6 if lines else 2.8)  # words a second a viewer can take in
        end = max(talk_end + pace["tail"], start + pace["least"], start + reading if not lines else 0) + scene.get("hold", 0)
        if n == len(board["scenes"]) - 1:
            end += .8
        names = labels(scene)
        spread_to = talk_end if lines else end - 1.2
        at = place(names, said, start + pace["lead"] * .6, max(spread_to, start + 1.2))
        for i, cue in enumerate(scene.get("cues", [])):  # "cues": seconds from the start of the scene, or null
            if cue is not None and i < len(at):
                at[i] = round(start + cue, 2)
        scenes.append({k: v for k, v in scene.items() if k != "narration"} | dict(start=round(start, 2), end=round(end, 2), talkEnd=round(max(talk_end, start + 1), 2), at=at))
        t = round(end, 2)
    for a, b in zip(caps, caps[1:]):
        a["end"] = min(a["end"], b["start"])
    return scenes, caps, clips, t


def mix(clips, total, out, target):
    """Lays the spoken lines on one track, sets the overall loudness, and measures it for the waveform."""
    rate = 48000
    track = array.array("h", bytes(int(total * rate) * 2))
    for c in clips:
        if c["wav"]:
            x, _ = read(c["wav"])
            at = int(c["start"] * rate)
            x = x[:max(0, len(track) - at)]
            track[at:at + len(x)] = x
    raw = out / "audio/mix-raw.wav"
    write(raw, track, rate)
    if any(c["wav"] for c in clips):
        ffmpeg("-i", raw, "-af", f"aformat=channel_layouts=stereo,loudnorm=I={target}:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false", "-ar", "48000", "-c:a", "pcm_s16le", out / "audio/mix.wav")
        raw.unlink()
    else:
        raw.replace(out / "audio/mix.wav")
    small = track[::6]
    db = loudness(small, rate // 6) if any(c["wav"] for c in clips) else []
    return [int(max(0, min(99, (max(db[i:i + 5]) + 38) * 99 / 38))) for i in range(0, len(db) - 4, 5)]


def pretend_levels(clips, total):
    """A stand-in waveform for silent previews."""
    return [int(35 + 60 * abs(((i * 37) % 23) / 23 - .4)) if any(c["start"] <= i / 20 < c["start"] + c["dur"] for c in clips) else 0 for i in range(int(total * 20))]


def write_page(board, out, spoken, name, scale=1.0):
    """Builds the page in `out`. Returns the timing data."""
    scenes, caps, clips, total = schedule(board, spoken)
    real = any(c["wav"] for c in clips)
    levels = mix(clips, total, out, -16)
    w, h = FORMATS[board["format"]]
    style = PRESETS["styles"][board["style"]]
    names = board.get("speakers", {})
    people = list(dict.fromkeys(c["voice"] for c in clips))
    lights = board.get("lights", board["style"] == "future")  # only "future" has light rays unless asked
    data = dict(width=w, height=h, scale=scale, total=total, scenes=scenes, captions=caps, theme=style["theme"], styleName=board["style"],
                lights=lights, levels=levels if real else pretend_levels(clips, total),
                people=[dict(voice=v, name=names.get(v) or ("Host" if v == "me" else v.split("_")[-1].title())) for v in people],
                turns=[dict(voice=c["voice"], start=round(c["start"], 2), end=round(c["start"] + c["dur"], 2)) for c in clips])
    custom = sorted({s["module"] for s in scenes if s["type"] == "custom"})
    three = any(s["type"].endswith("3d") for s in scenes) or any("Kit.three" in (ROOT / m).read_text(encoding="utf-8") for m in custom)
    for folder in ("fonts", "custom"):
        shutil.rmtree(out / folder, ignore_errors=True)
    shutil.copytree(ROOT / "engine/fonts", out / "fonts", ignore=shutil.ignore_patterns("*.txt"))
    for f in ("core.js", "scenes.js", "kit.css") + (("scenes3d.js",) if three else ()):
        shutil.copy(WEB / f, out / f)
    if three:
        for f in ("three.module.js", "three.core.js"):
            shutil.copy(ROOT / "node_modules/three/build" / f, out / f)
    for m in custom:
        (out / "custom").mkdir(exist_ok=True)
        shutil.copy(ROOT / m, out / "custom" / m.split("/")[-1])
    late = [m for m in custom if three]
    own = "".join(f'<script src="custom/{html.escape(m.split("/")[-1])}"></script>\n' for m in custom if m not in late)
    load3d = ('<script type="importmap">{"imports":{"three":"./three.module.js"}}</script>\n<script>window.Kit3D = import("./scenes3d.js")'
              + "".join(f'.then(() => import("./custom/{m.split("/")[-1]}"))' for m in late) + ";</script>\n") if three else ""
    shape = ("tall" if h > w else "wide") + (" social" if board.get("social") and h > w else "")
    theme = ";".join(f"--{k}:{v}" for k, v in style["theme"].items())
    room = 40 + max(len(board.get("brand", "")) * 24, len(board.get("badge", "")) * 14.5) if h <= w else 0
    e = html.escape
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><title>{e(name)}</title>
<meta name="viewport" content="width={int(w * scale)}, height={int(h * scale)}">
<link rel="icon" href="data:,"><link rel="stylesheet" href="kit.css"></head>
<body style="width:{int(w * scale)}px;height:{int(h * scale)}px">
<div id="root" data-composition-id="main" data-no-timeline data-start="0" data-duration="{total}" data-width="{int(w * scale)}" data-height="{int(h * scale)}" style="width:{int(w * scale)}px;height:{int(h * scale)}px">
<div id="stage" class="stage {board['style']} {shape}{'' if lights or board['style'] != 'future' else ' clean'}" style="width:{w}px;height:{h}px;transform:scale({scale});--brandroom:{min(560, room):.0f}px;{theme}">
<div id="bg" data-layout-ignore></div><canvas id="gl" data-layout-ignore style="visibility:hidden"></canvas>
<div id="film"></div><div id="sweep" data-layout-ignore></div>
<div id="mark"><div id="brand">{e(board.get('brand', ''))}</div><div id="badge">{e(board.get('badge', ''))}</div></div><div id="clock"></div>
<div id="captions"></div><div id="progress" data-layout-ignore></div></div>
{'<audio id="voice" src="audio/mix.wav" data-start="0" data-duration="' + str(total) + '" data-track-index="5" data-volume="1"></audio>' if real else ''}
</div>
<script>window.DATA = {json.dumps(data, ensure_ascii=False).replace('</', '<' + chr(92) + '/')};</script>
<script src="core.js"></script><script src="scenes.js"></script>
{own}{load3d}<script>window.__hf = window.__hf || {{}}; window.__hf.buildReady = window.__hf.buildReady || {{}}; window.KitReady = window.__hf.buildReady.kit = Kit.boot();</script>
</body></html>
"""
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / "meta.json").write_text(json.dumps(dict(id=name, name=name)), encoding="utf-8")
    (out / "hyperframes.json").write_text("{}", encoding="utf-8")
    (out / "timing.json").write_text(json.dumps(dict(total=total, scenes=[dict(type=s["type"], start=s["start"], end=s["end"], at=s["at"]) for s in scenes],
                                                     lines=[dict(start=round(c["start"], 2), dur=round(c["dur"], 2), voice=c["voice"], text=c["text"]) for c in clips]), indent=1), encoding="utf-8")
    return dict(total=total, scenes=scenes, captions=caps, clips=clips, people=data["people"], size=dict(width=int(w * scale), height=int(h * scale)))


def stamp(t, comma=","):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02}{comma}{ms % 1000:03}"


def transcript(made, out, name, title):
    """Subtitles (.srt, .vtt) and a readable transcript with speakers and chapter times."""
    caps, who = made["captions"], {p["voice"]: p["name"] for p in made["people"]}
    (out / f"{name}.srt").write_text("\n".join(f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}\n" for i, c in enumerate(caps, 1)), encoding="utf-8")
    (out / f"{name}.vtt").write_text("WEBVTT\n\n" + "\n".join(f"{stamp(c['start'], '.')} --> {stamp(c['end'], '.')}\n{c['text']}\n" for c in caps), encoding="utf-8")
    rows, last = [f"# {title}", ""], None
    for c in made["clips"]:
        if c["scene"] != last:
            last = c["scene"]
            s = made["scenes"][last]
            rows += ["", f"## {s.get('title') or s.get('text') or 'Part ' + str(last + 1)} ({int(s['start'] // 60)}:{int(s['start'] % 60):02})", ""]
        rows.append(f"**{who[c['voice']]}:** {c['text']}")
    (out / f"{name}-transcript.md").write_text("\n".join(rows) + "\n\nNarration is AI-generated.\n", encoding="utf-8")
