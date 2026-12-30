# Rules for Claude in this kit

- A video is a storyboard JSON in `storyboards/`. Styles, voices and tones come from `presets/presets.json`.
- When the user does not choose, mix voices and tones to fit the content, and say what you chose.
- Show the scene list and narration before building anything long.
- Build with `.venv\Scripts\python engine\build.py <file>`, then `npx hyperframes check` in `output/<name>`,
  then look at a frame from every scene (`npx hyperframes snapshot --at ...`) before rendering.
- Figures must come from the user or a source they give. Label anything invented on screen with `badge`.
- Never commit `my-voice/` recordings, `output/`, or anything confidential.
- Set `DO_NOT_TRACK=1` for every HyperFrames command.
- New scene types go in `engine/template.src`. Animations must depend only on the timeline time
  (no `Date.now()`, `Math.random()` or network requests).
