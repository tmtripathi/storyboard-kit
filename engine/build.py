"""Generic storyboard builder.

    .venv\\Scripts\\python engine\\build.py storyboards\\example.json
    cd output\\example
    npx hyperframes check
    npx hyperframes render -o example.mp4
"""
import glob, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
PRESETS = json.loads((ROOT / "presets/presets.json").read_text(encoding="utf-8"))
REFERENCE = ("The morning report is ready. We checked every account twice, and the numbers agree. "
             "Please take a moment to read it, and tell me what you think.")


def reference_voice(voice, out_dir):
    """A short clip the expressive engine copies the voice from."""
    out = out_dir / f"{voice}.wav"
    if voice == "me":
        mine = next(iter(glob.glob(str(ROOT / "my-voice/me.*"))), None)
        if not mine:
            return None
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mine, "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,highpass=f=70,loudnorm=I=-20:TP=-2",
                        "-ar", "24000", "-ac", "1", str(out)], check=True)
    elif not out.exists():
        import kokoro_onnx
        cache = os.path.expanduser("~/.cache/hyperframes/tts")
        kokoro = kokoro_onnx.Kokoro(f"{cache}/models/kokoro-v1.0.onnx", f"{cache}/voices/voices-v1.0.bin")
        samples, rate = kokoro.create(REFERENCE, voice=voice, speed=1.0, lang="en-gb" if voice.startswith("b") else "en-us")
        sf.write(out, samples, rate)
    return out


def main(path):
    board = json.loads(Path(path).read_text(encoding="utf-8"))
    name = Path(path).stem
    style = PRESETS["styles"][board.get("style", "corporate")]
    out = ROOT / "output" / name
    for sub in ("assets", "refs", "takes"):
        (out / sub).mkdir(parents=True, exist_ok=True)

    jobs = []
    for n, scene in enumerate(board["scenes"]):
        for i, line in enumerate(scene["narration"]):
            voice = line.get("voice", style["voices"][0])
            tone_name = line.get("tone", style["tones"][0])
            tone = PRESETS["tones"][tone_name]
            ref = reference_voice(voice, out / "refs")
            if ref is None:
                voice = board.get("fallback_voice", "am_michael")
                print("no recording in my-voice, using", voice)
                ref = reference_voice(voice, out / "refs")
            key = hashlib.md5(f"{voice}|{line['text']}|{tone}".encode() + ref.read_bytes()).hexdigest()[:12]
            jobs.append(dict(name=f"s{n}_{i}", scene=n, voice=voice, text=line["text"], key=key, **tone))
    (out / "jobs.json").write_text(json.dumps(jobs, indent=1), encoding="utf-8")
    subprocess.run([str(ROOT / ".venv-expressive/Scripts/python.exe"), str(ROOT / "engine/voices.py"), str(out)], check=True)

    scenes, voices, t = [], [], 0.0
    for n, scene in enumerate(board["scenes"]):
        start, cur = t, t + 0.7
        for job in (j for j in jobs if j["scene"] == n):
            wav = f"assets/{job['name']}.wav"
            trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
            chain = f"{trim}{trim}atempo={job['tempo']},loudnorm=I={job['lufs']}:TP=-1.5:LRA=11,aresample=48000"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / f"takes/{job['key']}.wav"),
                            "-af", chain, str(out / wav)], check=True)
            dur = sf.info(out / wav).duration
            voices.append(dict(src=wav, start=round(cur, 2), dur=round(dur - 0.01, 2), text=job["text"]))
            cur += dur + 0.4
        length = round(max(cur - start + 1.1, 6.0), 2)
        scenes.append(dict(scene, start=round(start, 2), dur=length))
        t = round(start + length, 2)

    data = dict(total=t, scenes=scenes, voices=voices, theme=style["theme"], brand=board.get("brand", ""),
                badge=board.get("badge", ""), lights=board.get("lights", False))
    clips = "\n".join(f'<section id="s{n}" class="clip" data-start="{s["start"]}" data-duration="{s["dur"]}" '
                      f'data-track-index="{n % 2}"></section>' for n, s in enumerate(scenes))
    audio = "\n".join(f'<audio id="a{i}" src="{v["src"]}" data-start="{v["start"]}" data-duration="{v["dur"]}" '
                      'data-track-index="5"></audio>' for i, v in enumerate(voices))
    html = (ROOT / "engine/template.src").read_text(encoding="utf-8")
    html = (html.replace("__CLIPS__", clips).replace("__AUDIO__", audio).replace("__TOTAL__", str(t))
                .replace("__DATA__", json.dumps(data).replace("</", "<\\/")))
    (out / "index.html").write_text(html, encoding="utf-8")
    shutil.copy(ROOT / "node_modules/gsap/dist/gsap.min.js", out / "gsap.min.js")
    (out / "meta.json").write_text(json.dumps({"id": name, "name": name}), encoding="utf-8")
    (out / "hyperframes.json").write_text("{}", encoding="utf-8")
    print(f"built {out}  ({t} seconds)")


if __name__ == "__main__":
    main(sys.argv[1])
