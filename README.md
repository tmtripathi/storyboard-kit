# Storyboard kit

Write a short storyboard file, pick a style, voices and tones, and get a narrated 1080p video with captions.
Everything renders on your own PC.

## What you need

Windows, [Node.js](https://nodejs.org) 22+, [Python](https://python.org) 3.10+, [FFmpeg](https://ffmpeg.org) on PATH,
about 10 GB of free disk, and optionally an NVIDIA GPU (much faster narration).
Read [OFFICE_USE.md](OFFICE_USE.md) before installing anything on a work PC.

## Set up (once, needs internet)

```powershell
.\setup.ps1
```

With an NVIDIA GPU:

```powershell
.\setup.ps1 -Gpu
```

## Make a video

```powershell
.venv\Scripts\python engine\build.py storyboards\example.json
```

```powershell
cd output\example
```

```powershell
npx hyperframes check
```

```powershell
npx hyperframes render -o example.mp4
```

The first build downloads the voice model (a few GB).

## Using it with Claude Code

Open this folder in Claude Code and ask, for example:

> Make a storyboard on corporate actions. Style boardroom. Voices me and bf_emma. Calm, then urgent for the deadline.

More prompts are in [PROMPTS.md](PROMPTS.md). Claude reads [CLAUDE.md](CLAUDE.md) for the rules.

## Storyboard file

| Field | Meaning |
|---|---|
| `style` | one of the 10 styles in `presets/presets.json` |
| `brand`, `badge` | text shown top right |
| `lights` | `true` adds light rays, `false` keeps the background calm |
| `scenes[].type` | `title`, `points`, `flow`, `compare`, `bars`, `line` |
| `scenes[].narration[]` | `voice`, `tone`, `text` (leave voice or tone out to use the style's default) |

See `storyboards/example.json` for every scene type. Keep about 3 to 5 items in a scene, or they will not fit.

## Your own voice

Record about 30 seconds of natural speech (the first 10 matter most) and save it as `my-voice/me.m4a`,
or run `.\my-voice\record.ps1`. Use voice `me` in a storyboard. Without a recording, a preset voice is used.
The recording is excluded from git. Only clone a voice with its owner's clear permission.

## Inventory

- Our 10 styles, 10 tones and voices: [presets/README.md](presets/README.md)
- HyperFrames and Videowright style guides: [styles-library/README.md](styles-library/README.md)
- Models and libraries: [DEPENDENCIES.md](DEPENDENCIES.md)

## Examples with 3D and richer animation

`examples/custody.template.src` and `examples/settlement.template.src` are the hand-built films (WebGL light,
three.js 3D, chart races, radar). They are reference code for Claude to borrow from, not runnable on their own.
