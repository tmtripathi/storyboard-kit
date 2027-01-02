# Writing a storyboard

A storyboard is one JSON file. `python kit.py check FILE` explains every mistake in plain words, in seconds, without recording anything.

## The file
```json
{
  "title": "Why trades fail",
  "format": "wide",
  "style": "corporate",
  "brand": "BAT",
  "badge": "Fictional, for illustration",
  "scenes": [
    {"type": "statement", "text": "One late instruction can delay a whole chain.",
     "narration": [{"voice": "bf_emma", "tone": "calm", "text": "One late instruction can delay a whole chain."}]}
  ]
}
```

| Field | Meaning |
|---|---|
| `format` | `wide` 16:9 explainer, 60 to 120 s. `short` 16:9 with faster pacing, 30 to 60 s. `reel` 9:16, 20 to 45 s. `podcast` audio, with a waveform video if you add `--video` |
| `style` | `corporate`, `boardroom`, `newsroom`, `whiteboard`, `playful`, `future`, `incident`. See `presets/README.md` |
| `brand`, `badge` | Shown top right on every scene. Use `badge` to label invented content |
| `title` | Name for the transcript and the audio file |
| `speakers` | Podcast names: `{"am_michael": "Michael"}` |
| `engine` | Force `chatterbox`, `kokoro`, `windows` or `silent`. Leave out for the best one on this PC |
| `fallback_voice` | Who speaks for `me` when there is no recording. Default `am_michael` |
| `lights` | `true` adds moving light rays to any style. `future` has them unless you set `false`, which also removes its glow |
| `social` | `true` on a reel keeps text clear of the buttons that social apps draw. Leave out for internal use |
| `about` | A note to yourself. Never shown |

## Every scene
`type`, `title`, `narration`, and optionally:

| Field | Meaning |
|---|---|
| `kicker` | Small line above the title |
| `source` | "Source: ..." at the bottom. Use it for every real figure |
| `note` | The same place, without the word "Source" |
| `hold` | Extra seconds at the end |
| `cues` | Seconds from the start of the scene for each item, when the automatic timing is wrong: `[0.5, null, 4]` |

**Items appear when the voice mentions them.** Use the same main word on screen and in the narration ("Match" and "the details must match"), in the same order. Items the voice never mentions are spread evenly.

## Narration
A line of text, or a list of lines:

| Field | Meaning |
|---|---|
| `text` | What the caption shows |
| `say` | What the voice reads, if different: numbers and codes in words |
| `voice`, `tone` | See `guides/voices.md`. Left out, the style's defaults are used |
| `pause` | Seconds before this line (default 0.32) |
| `take` | `2`, `3`... gives another reading of the same line (Chatterbox) |
| `tempo` | Speed, for example `1.05` |
| `audio` | A recording to use instead of a voice, for example `my-voice/line1.wav`. `text` must match it |

Length: about 2.3 words a second including pauses. 30 s is 70 words, 90 s is 200. A three-minute podcast is about 450.

## Scene types
Copy working versions from `storyboards/samples.json`. An "item" is text, or `{"label": "...", "note": "..."}`. Limits in brackets are for reels.

| Type | Use it for | Fields |
|---|---|---|
| `title` | Opening | `title`, `sub` |
| `statement` | One sentence that must land | `text` |
| `number` | One figure, counting up | `value`, `label`, `prefix`, `unit`, `from` |
| `points` | Parallel ideas | `items` 1 to 6 (5) |
| `flow` | A process in order | `steps` 2 to 6 (5) |
| `decision` | Who does what, yes or no | `question`, `yes` and `no`: `{"label", "items"}` up to 6 each |
| `timeline` | Events against a clock | `events` 2 to 7 (5): `{"when", "label", "note", "flag": true}`. `flag` marks the problem |
| `compare` | Before and after, us and them | `left`, `right`: `{"heading", "rows"}` up to 7, `verdict` |
| `table` | Status by market, client or team | `columns` 2 to 6, `rows` up to 8 (7), `highlight` row number. A cell starting with `!` is marked as a problem |
| `bars` | Compare amounts | `labels`, `values` 2 to 8 (6), `unit`, `prefix`, `highlight` |
| `line` | Change over time | `labels`, `values` 2 to 12 (7), `unit`, `prefix` |
| `race` | Rankings that change | `labels` (periods), `series` 2 to 7 (6): `{"name", "values"}`, `highlight`, `unit` |
| `share` | Parts of a whole | `labels`, `values` 2 to 6, `unit`, `highlight` |
| `radar` | Strengths on several measures | `labels` 3 to 8, `series` 1 to 3, `max` |
| `quote` | Someone's words | `text`, `by` |
| `bars3d` | A few amounts, with impact | as `bars`, 2 to 7 (5) |
| `gates3d` | A trade passing checks | `steps` 2 to 5 (4), `stop`: the gate that holds it |
| `balance3d` | Two sides that agree or do not | `left`, `right`: `{"label", "value", "weight"}`, `verdict`. Equal weights stay level |
| `talk` | Podcast: who speaks, and the live waveform | none |
| `custom` | Your own animation | `module`, `data`, `items`. See `guides/custom-scenes.md` |

Text shrinks to fit, but only while it stays readable. If the check says it does not fit, use fewer words or two scenes.
