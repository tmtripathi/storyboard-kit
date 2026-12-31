---
name: podcast
description: Write and produce a podcast with two or more voices, plus transcript and optional waveform video, with this kit. Use when the user asks for a podcast, a conversation, an interview or an audio briefing.
---
1. Read `guides/voices.md`, and `storyboards/podcast.json` as the model. Take the facts from the user's source only.
2. Default: 3 minutes, about 450 words, two voices with different jobs. The host asks what a listener would ask; the expert explains. Add a third voice only for a third role.
3. Write turns of 1 to 3 sentences. Use reactions, short questions and one concrete case. No lists read aloud, and nothing that needs a picture.
4. One point in each scene. The scene `title` becomes the chapter name in the transcript.
5. Show the script and wait for the OK.
6. `private/<name>.json` with `"format": "podcast"` and `speakers`. Then `python kit.py render private/<name>.json`, adding `--video` for the waveform film.
7. Hand over the `.m4a`, the transcript and the subtitles. Say that the voices are AI-generated, and which lines to listen to: numbers, names and codes.
