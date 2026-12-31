"""Turns narration lines into audio with the best engine on this PC. Takes are cached and shared by all storyboards."""
import hashlib, json, os, re, sys

from board import PRESETS
from timing import align, estimate, tidy
from tools import CACHE, ROOT, SETTINGS, WINDOWS, chatterbox_files, ffmpeg, first, kokoro_files, run, venv_python

TAKES, REFS = CACHE / "takes", CACHE / "refs"
REFERENCE = ("The morning report is ready. We checked every account twice, and the numbers agree. "
             "Please take a moment to read it, and tell me what you think.")
SHAPE = ("exaggeration", "cfg", "temperature")  # these change the recording itself; tempo and loudness are applied afterwards


def kokoro_python():
    return first(SETTINGS.get("python_voices"), venv_python(".venv"))


def chatterbox_python():
    return first(SETTINGS.get("python_expressive"), venv_python(".venv-expressive"))


def available():
    k = bool(kokoro_python() and kokoro_files())
    return {"chatterbox": bool(chatterbox_python() and chatterbox_files() and k), "kokoro": k, "windows": WINDOWS, "silent": True}


def digest(*parts):
    return hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:16]


def speak(engine, jobs):
    """Makes the takes that are not in the cache yet."""
    jobs = list({j["out"]: j for j in jobs if not (ROOT / j["out"]).exists()}.values())
    if not jobs:
        return
    TAKES.mkdir(parents=True, exist_ok=True)
    print(f"  recording {len(jobs)} new line{'s' * (len(jobs) > 1)} with {engine}", flush=True)
    listing = CACHE / f"jobs-{os.getpid()}.json"
    listing.write_text(json.dumps(dict(root=str(ROOT), jobs=jobs, kokoro=[str(p) for p in kokoro_files() or ()],
                                       chatterbox=str(chatterbox_files() or ""))), encoding="utf-8")
    if engine == "windows":
        run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ROOT / "engine/speak_windows.ps1", listing], what="Windows voices")
    else:
        python = chatterbox_python() if engine == "chatterbox" else kokoro_python()
        run([python, ROOT / f"engine/speak_{engine}.py", listing], show=True, what=f"The {engine} voice engine")
    listing.unlink()


def references(voices):
    """Short clips that Chatterbox copies each voice from: your recording, or a Kokoro sample."""
    REFS.mkdir(parents=True, exist_ok=True)
    speak("kokoro", [dict(out=f"cache/refs/{v}.wav", voice=v, text=REFERENCE, lang=v[0]) for v in voices if v != "me"])
    if "me" in voices:
        mine = recording()
        out = REFS / f"me-{digest(mine.stat().st_size, mine.stat().st_mtime_ns)}.wav"
        if not out.exists():
            ffmpeg("-i", mine, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,highpass=f=70,loudnorm=I=-20:TP=-2",
                   "-ar", "24000", "-ac", "1", out)
        return {**{v: REFS / f"{v}.wav" for v in voices}, "me": out}
    return {v: REFS / f"{v}.wav" for v in voices}


def recording():
    return first(*(ROOT / f"my-voice/me.{x}" for x in ("wav", "m4a", "mp3", "flac")))


def choose(board, wanted=None, draft=False):
    ok, wanted = available(), wanted or board.get("engine")
    if wanted:
        if not ok[wanted]:
            sys.exit(f'The {wanted} voice engine is not ready on this PC. Run  python kit.py doctor.')
        return wanted
    order = ("kokoro", "windows", "silent") if draft else ("chatterbox", "kokoro", "windows", "silent")
    return next(k for k in order if ok[k])


def narrate(board, out, engine):
    """Returns, for each scene, its spoken lines with a cleaned 48 kHz WAV and the start of every phrase."""
    style = PRESETS["styles"][board["style"]]
    plan, notes = [], set()
    for scene in board["scenes"]:
        for i, line in enumerate(scene.get("narration", [])):
            voice = line.get("voice") or style["voices"][0]
            if voice == "me" and not line.get("audio") and engine != "silent" and (engine != "chatterbox" or not recording()):
                voice = board.get("fallback_voice") or "am_michael"
                notes.add("there is no recording in my-voice" if engine == "chatterbox" else f"{engine} cannot copy your voice")
            tone = dict(PRESETS["tones"][line.get("tone") or style["tones"][0]])
            tone["tempo"] = line.get("tempo") or tone["tempo"]
            plan.append(dict(line=line, voice=voice, tone=tone, say=line.get("say") or line["text"]))
        scene["_lines"] = len(scene.get("narration", []))
    for n in notes:
        print(f'  note: {n}, so "me" is spoken by {board.get("fallback_voice") or "am_michael"}')

    spoken = [p for p in plan if not p["line"].get("audio")]
    refs = references(sorted({p["voice"] for p in spoken})) if engine == "chatterbox" and spoken else {}
    for p in spoken:
        shape = [p["tone"][k] for k in SHAPE] if engine == "chatterbox" else []
        mark = refs[p["voice"]].stem if refs else p["voice"]
        p["take"] = TAKES / f"{digest(engine, mark, p['say'], shape, p['line'].get('take', 1))}.wav"
    if engine != "silent":
        speak(engine, [dict(out=p["take"].relative_to(ROOT).as_posix(), voice=p["voice"], text=p["say"], lang=p["voice"][0],
                            ref=str(refs.get(p["voice"], "")), take=p["line"].get("take", 1),
                            gender=PRESETS["voices"][p["voice"]].get("gender", "female"),
                            **{k: p["tone"][k] for k in SHAPE}) for p in spoken])

    (out / "audio").mkdir(parents=True, exist_ok=True)
    done, plan_iter = [], iter(enumerate(plan))
    for scene in board["scenes"]:
        lines = []
        for _ in range(scene.pop("_lines")):
            i, p = next(plan_iter)
            text, wav = p["line"]["text"], None
            if engine == "silent" and not p["line"].get("audio"):
                ph, starts, dur = estimate(text)
            else:
                src = ROOT / p["line"]["audio"] if p["line"].get("audio") else p["take"]
                raw, tight, wav = out / f"audio/{i}-raw.wav", out / f"audio/{i}-tidy.wav", out / f"audio/{i}.wav"
                tempo = 1 if p["line"].get("audio") else p["tone"]["tempo"]
                ffmpeg("-i", src, "-af", f"highpass=f=65,atempo={tempo}", "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", raw)
                tidy(raw, tight)
                level(tight, wav, p["tone"]["lufs"])
                ph, starts, dur = align(tight, p["say"])
                shown = align(tight, text)
                if p["say"] != text:  # captions show "text", so their phrases come from it
                    ph, starts = shown[0], (starts if len(shown[0]) == len(ph) else shown[1])
                raw.unlink(), tight.unlink()
            lines.append(dict(text=text, voice=p["voice"], asked=p["line"].get("voice") or p["voice"], wav=wav, dur=dur, phrases=ph, starts=starts, pause=p["line"].get("pause", .32)))
        done.append(lines)
    return done


def level(src, dst, target):
    """Evens out and sets the loudness of one line, so that a quiet tone stays quieter than a loud one."""
    chain = "acompressor=threshold=-22dB:ratio=2.5:attack=8:release=140"
    log = ffmpeg("-i", src, "-af", f"{chain},apad=pad_dur=1,ebur128", "-f", "null", "-")
    found = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
    gain = target - float(found[-1]) if found and float(found[-1]) > -60 else 0
    ffmpeg("-i", src, "-af", f"{chain},volume={gain:.1f}dB,alimiter=limit=0.84:level=false", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", dst)

