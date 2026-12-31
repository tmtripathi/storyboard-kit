"""Speaks the lines in a jobs file with Kokoro. Runs in .venv; voice.py starts it."""
import json, sys
from pathlib import Path
import kokoro_onnx, soundfile as sf

plan = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
engine = kokoro_onnx.Kokoro(*plan["kokoro"])
for i, job in enumerate(plan["jobs"], 1):
    samples, rate = engine.create(job["text"], voice=job["voice"], speed=1.0, lang="en-gb" if job["lang"] == "b" else "en-us")
    out = Path(plan["root"]) / job["out"]
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out, samples, rate, subtype="PCM_16")
    print(f"    {i}/{len(plan['jobs'])} {job['voice']}: {job['text'][:60]}", flush=True)
