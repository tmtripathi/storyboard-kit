# Storyboard kit

Write a short storyboard file and get a narrated video, a vertical reel or a podcast, made entirely on your own PC.
Built to be used with Claude Code: open this folder, give a brief, approve the script, get the film.

- **Four outputs:** explainer (16:9), short video, reel (9:16), podcast with transcript and subtitles.
- **20 scene types:** flows, decision paths, timelines, tables, six kinds of chart, three 3D scenes, and your own.
- **Seven styles** that differ in layout, movement and charts, not only in colour.
- **Voices:** 10 tones, 10 preset voices, or a copy of your own. Items appear on screen as the voice names them.
- **Local and open source:** no account, no subscription, no web access once it is installed.

At work, read [OFFICE_USE.md](OFFICE_USE.md) first.

## Set up once
You need Windows, [Node.js](https://nodejs.org) 22+, [Python](https://python.org) 3.10+ and [FFmpeg](https://ffmpeg.org). Microsoft Edge or Chrome does the drawing.

```powershell
.\setup.ps1
```

That is enough to make videos with the plain Windows voices. For natural voices, or tones and your own voice:

```powershell
.\setup.ps1 -Voices kokoro -GetModels
```

```powershell
.\setup.ps1 -Voices expressive -Gpu -GetModels
```

Leave out `-Gpu` without an NVIDIA card.

## Use it with Claude
Open the folder in Claude Code and ask, for example:

> Make a 90-second explainer on why settlements fail, for new joiners. Use the facts in private/notes.md.

Claude reads [CLAUDE.md](CLAUDE.md) and the [guides](guides), shows you the script, and waits for your OK. More examples: [PROMPTS.md](PROMPTS.md).

## Use it yourself

| Command | Does |
|---|---|
| `python kit.py doctor` | Shows what works on this PC and how to fix the rest |
| `python kit.py new my-topic --format reel` | Starts `private/my-topic.json` |
| `python kit.py check FILE` | Finds mistakes, text that does not fit, and overlaps |
| `python kit.py frames FILE` | The same, with a picture of every scene |
| `python kit.py draft FILE` | A quick half-size video with a quick voice |
| `python kit.py render FILE` | The finished MP4, or the podcast audio (`--video` adds a waveform film) |
| `python kit.py studio FOLDER` | Opens an HTML film with an **Export MP4** button ([guide](guides/html-films.md)) |
| `python kit.py export FOLDER` | Makes the MP4 of an HTML film, plus a smaller copy for messaging |
| `python kit.py pack FOLDER` | Puts a film into **one `.html` file** that plays by itself (`render` and `export` do this too) |
| `python kit.py catalogue --voices` | A page showing every style and scene, and every tone and voice |

Try `python kit.py frames storyboards/settlement.json`.

## What is where

| Folder | Holds |
|---|---|
| `private/` | Your real work. Git ignores it, so it cannot be published by accident |
| `storyboards/` | Fictional examples to copy |
| `scenes/` | Example custom animations |
| `guides/`, `.claude/skills/` | What Claude needs to know |
| `presets/` | Styles, tones and voices |
| `engine/`, `kit.py` | The machinery |
| `styles-library/` | Style guides from another open project, for ideas |
| `output/`, `cache/`, `models/` | Made on your PC, ignored by git |

## Licence
[MIT](LICENSE) for this kit. The tools it uses have their own licences: [DEPENDENCIES.md](DEPENDENCIES.md).
