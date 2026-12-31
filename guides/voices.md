# Voices

## Engines
`kit.py` uses the best one that is ready. `python kit.py doctor` shows which.

| Engine | Sound | Speed | Needs |
|---|---|---|---|
| `chatterbox` | Tones, and a copy of your own voice | About 8 s for each line on a small NVIDIA card (4 GB), about 35 s on the processor | `.venv-expressive`, 3 GB of models |
| `kokoro` | Clear and natural, one tone | Faster than speech, on any PC | `.venv`, 0.35 GB of models |
| `windows` | Robotic, fine for timing | Instant | Nothing |
| your recordings | Best of all | None | `"audio": "my-voice/line1.wav"` on each line |

`draft` always uses a fast engine. `render` uses Chatterbox if it is ready; add `--engine kokoro` to choose.

**Chatterbox is no longer maintained by its authors.** It works, and it is open source (MIT), but expect no fixes. The engines are separate small files (`engine/speak_*.py`), so another can be added without touching the rest: read the jobs file, write one 16-bit WAV for each job, and add its name in `engine/voice.py` and `engine/board.py`.

## Voices
- `me`: your own, copied from `my-voice/me.wav` or `me.m4a` (30 seconds; the first 10 matter most). Chatterbox only.
- American: `af_heart`, `af_bella`, `af_nicole`, `af_sarah`, `am_michael`, `am_fenrir`, `am_puck`.
- British: `bf_emma`, `bm_george`, `bm_fable`.

Good pairs: `me` with `bf_emma`; `am_michael` with `bf_emma` for podcasts; `bm_george` for controls and incidents; `am_fenrir` for tension.

## Tones
`calm`, `warm`, `neutral`, `confident`, `happy`, `excited`, `serious`, `sad`, `urgent`, `hushed`. They set intensity, pace and loudness. The words carry the emotion, so write a tense line if you want a tense reading. With Kokoro and Windows voices only pace and loudness change.

## Getting a good reading
- Misread word: write it in `say` the way it sounds, changing as little as possible, or choose another word.
- Codes: `"say": "M T five four eight"`. Abbreviations: write the full words the first time.
- Flat or odd reading: `"take": 2`. Only that line is recorded again.
- Aim for lines of 8 to 25 words. Long lines take longer to redo, and the check warns above 60.
- Takes are kept in `cache/takes` and shared by all storyboards. Changing speed, loudness, pictures or order records nothing again.

You cannot hear the result. Ask the user to listen, and name the lines most worth checking: numbers, names, British voices, and anything spoken by `me`.

## Model files, if this PC cannot download them
`setup.ps1 -Voices expressive -GetModels` fetches these and checks their fingerprints. Otherwise copy them by hand, or point `kit.config.json` at a folder that has them.

| Folder | Files | From |
|---|---|---|
| `models/kokoro` | `kokoro-v1.0.onnx` (310 MB), `voices-v1.0.bin` (26 MB) | github.com/thewh1teagle/kokoro-onnx, release `model-files-v1.0` |
| `models/chatterbox` | `ve.safetensors`, `t3_cfg.safetensors` (2 GB), `s3gen.safetensors` (1 GB), `tokenizer.json`, `conds.pt` | huggingface.co/ResembleAI/chatterbox, revision `5bb1f6e` |

Chatterbox also needs Kokoro, which provides the sample that each preset voice is copied from.
