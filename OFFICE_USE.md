# Setting this up at work

A practical checklist, not legal advice.

## 1. What to ask IT for

| Need | Why | If it is refused |
|---|---|---|
| Node.js 22+, Python 3.10+, FFmpeg with libx264 | Run the kit, make MP4 files | Nothing works without these three |
| Microsoft Edge or Chrome, allowed to run without a window | Draws every frame | Set another Chromium browser in `kit.config.json` |
| npm packages, or your npm mirror | HyperFrames, three.js, puppeteer-core | Copy `node_modules` from a PC where setup ran |
| Python packages, or your PyPI mirror | Natural voices | Use Windows voices or your own recordings |
| github.com release files (337 MB) | Kokoro voice model | Have IT copy the two files into `models/kokoro` |
| huggingface.co (3 GB) | Chatterbox voice model | Have IT copy the five files into `models/chatterbox` |
| download.pytorch.org (2.5 GB) | Faster voices on an NVIDIA card | Leave out `-Gpu` |
| Python 3.11 | Chatterbox needs this version | If it is not installed, `uv` fetches it from GitHub |

These are needed **once**, during setup. Nothing is needed from the internet afterwards.

Disk: about 0.2 GB for video only, 1 GB with Kokoro, 6 GB with Chatterbox, 10 GB with NVIDIA support. Tested with 32 GB of memory; less should work, but films more slowly (not tested).

**Already have some of these?** Copy `kit.config.example.json` to `kit.config.json`, keep the lines you need, and point them at the existing browser, FFmpeg, Python environments or model folders.

## 2. Install

With company mirrors:

```powershell
.\setup.ps1 -Voices expressive -NpmRegistry https://your-npm-mirror -PipIndex https://your-pypi-mirror/simple
```

If Windows refuses to run the script:

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

If scripts are blocked altogether, this one command is enough for video:

```powershell
npm.cmd ci --ignore-scripts
```

Then check the result:

```powershell
python kit.py doctor
```

By hand you should also delete `node_modules\hyperframes\dist\vendor\npm` and `node_modules\hyperframes\dist\skills\media-use`. They hold GSAP and stock sounds, which are not open source. The kit does not use them, and `setup.ps1` removes them for you.

## 3. What leaves the PC

| | |
|---|---|
| **Claude** | Your prompts and the files Claude reads go to Anthropic. Follow your firm's rules on what it may see |
| **The kit** | Nothing. Usage tracking and update checks are switched off, model downloads are blocked, and the page checker refuses any web address |
| **Git** | Only what you push. This repository is public: keep real work in `private/`, or copy the kit into an internal repository |

To prove it to security, disconnect the network and run `python kit.py render storyboards/example.json`.

## 4. Before you share a film
- **Voices:** copy a voice only with its owner's clear permission. Say the narration is AI-generated where people may think otherwise. Chatterbox adds an inaudible watermark to its audio.
- **Content:** no client names, account details or internal figures without approval. Label anything invented.
- **Brand:** use your firm's name, logo and fonts only as its brand rules allow.
- **Licences:** everything installed is open source, but some parts are GPL or LGPL, and NVIDIA's libraries are free but not open source. [DEPENDENCIES.md](DEPENDENCIES.md) marks what to show legal. Using these tools to make a video does not put the video under their licences; passing the tools on to others is different, so ask first.
