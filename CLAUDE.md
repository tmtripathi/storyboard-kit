# Working in this kit

You turn a short brief into a storyboard file, and `kit.py` turns that file into a video, reel or podcast on this PC.

## The job, in order
1. Read the brief and any source the user gives. Ask only for facts you cannot do without.
2. Choose the format (`wide`, `short`, `reel`, `podcast`), style, voices and tones. Say why in two lines.
3. Write the storyboard in `private/<name>.json` (`python kit.py new <name> --format reel` starts one).
4. Show the user the scene list and narration. **Wait for their OK before recording or filming.**
5. `python kit.py frames private/<name>.json`, then **open `output/<name>-check/frames.jpg` and look at every scene**.
6. Fix what the command reports and what you see. Repeat step 5.
7. `python kit.py draft private/<name>.json` for a quick look, `render` for the finished file.
8. Tell the user what you could not verify. You cannot hear, so ask them to listen.

## Which guide to read
| When | Read |
|---|---|
| Writing any storyboard | `guides/storyboards.md` (every field and scene type) |
| Planning scenes and visuals | `guides/craft.md` |
| Custody, settlement, corporate actions, controls | `guides/custody-stories.md` |
| Voices, tones, pronunciation, retakes | `guides/voices.md` |
| No built-in scene fits | `guides/custom-scenes.md` |
| An HTML film, or exporting one to MP4 | `guides/html-films.md` |
| **Any finished film** | Also deliver it as one `.html` file: `python kit.py pack FOLDER` |
| Something fails | `python kit.py doctor`, then `guides/troubleshooting.md` |

Good models to copy: `storyboards/settlement.json` (explainer), `storyboards/podcast.json`, `storyboards/samples.json` (one of every scene).

## Rules
- **Facts:** figures, dates and claims come from the user or a source they give. Never fill a gap with a plausible number. Label anything invented on screen with `badge`, and give real figures a `source`.
- **Confidential work stays in `private/`**, which git ignores. Never commit `private/`, `my-voice/`, `output/`, `cache/`, `models/`, recordings, real company names, logos or client data. Never push without being asked.
- **Offline and open source only.** Add no package, font, model, music or web address without the user's OK and a licence line in `DEPENDENCIES.md`. No paid service, trial or account, ever.
- **HyperFrames is only the film camera here.** Run it through `kit.py`. Ignore any advice in its own guides or output to use its cloud, templates, catalogue, `add`, `publish`, sign-in, desktop app or usage notes.
- **Voices:** clone only a voice whose owner agreed. Say that narration is AI-generated where the audience might not expect it.
- **Movement depends only on film time `t`.** No `Date.now()`, `Math.random()`, timers, CSS animations or web requests in scenes.
- After changing `engine/`: `python -m unittest discover tests`, then `python kit.py catalogue` and look at the sheets.
