"""Speaks the lines in a jobs file with Chatterbox, copying each voice from its reference clip.
Runs in .venv-expressive; voice.py starts it. Uses an NVIDIA card when there is one."""
import json, os, sys, warnings, zlib
from pathlib import Path

warnings.filterwarnings("ignore")
import soundfile as sf
import torch
from chatterbox.tts import ChatterboxTTS

plan = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
gpu = torch.cuda.is_available()
torch.set_num_threads(max(2, (os.cpu_count() or 8) * 2 // 3))
print(f"    loading the voice model on the {'graphics card' if gpu else 'processor (expect about 10 seconds for each second of speech)'}", flush=True)
model = ChatterboxTTS.from_local(Path(plan["chatterbox"]), "cuda" if gpu else "cpu")
for i, job in enumerate(plan["jobs"], 1):
    torch.manual_seed(zlib.crc32(job["text"].encode()) + 7919 * int(job["take"]))  # another "take" number gives another reading
    wav = model.generate(job["text"], audio_prompt_path=job["ref"], exaggeration=job["exaggeration"],
                         cfg_weight=job["cfg"], temperature=job["temperature"])
    sf.write(Path(plan["root"]) / job["out"], wav.squeeze(0).cpu().numpy(), model.sr, subtype="PCM_16")
    print(f"    {i}/{len(plan['jobs'])} {job['voice']}: {job['text'][:60]}", flush=True)
