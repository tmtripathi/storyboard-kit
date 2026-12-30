"""Speaks every line in <folder>/jobs.json with Chatterbox. Run with .venv-expressive (build.py does this)."""
import hashlib, json, sys
from pathlib import Path
import soundfile as sf
import torch
from chatterbox.tts import ChatterboxTTS

out = Path(sys.argv[1])
jobs = [j for j in json.loads((out / "jobs.json").read_text(encoding="utf-8")) if not (out / f"takes/{j['key']}.wav").exists()]
if jobs:
    torch.set_num_threads(8)
    model = ChatterboxTTS.from_pretrained(device="cuda" if torch.cuda.is_available() else "cpu")
    for job in jobs:
        torch.manual_seed(int(hashlib.md5(job["key"].encode()).hexdigest()[:6], 16))
        wav = model.generate(job["text"], audio_prompt_path=str(out / f"refs/{job['voice']}.wav"),
                             exaggeration=job["exaggeration"], cfg_weight=job["cfg"], temperature=job["temperature"])
        sf.write(out / f"takes/{job['key']}.wav", wav.squeeze(0).numpy(), model.sr)
        print("spoke", job["name"], flush=True)
