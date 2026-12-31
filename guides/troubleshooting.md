# When something fails

Start with `python kit.py doctor`.

| What you see | Do this |
|---|---|
| "needs 3 fixes" | Follow each line; it names the scene and field |
| "the content does not fit" or "too small to read" | Fewer words, fewer items, or two scenes. Do not shrink the font in the CSS |
| "overlaps" in a chart or 3D scene | Shorten the labels (1 to 3 words) |
| An item appears too early or late | Use the same word on screen and in the narration, or set `cues` |
| A black scene | The check prints the browser's error. In a custom scene, look for a wrong name or a missing `data` field |
| Filming stops or is very slow | Close other programs. Filming opens several browsers at once and needs memory |
| "HyperFrames finished without a video" | Read `output/<name>/render.log`. Usual causes: FFmpeg without libx264, or a blocked browser |
| Browser blocked by policy | Set `"browser"` in `kit.config.json` to the approved Edge or Chrome (`kit.config.example.json` shows how) |
| `setup.ps1` cannot be loaded | `powershell -ExecutionPolicy Bypass -File .\setup.ps1`, or the single commands in `OFFICE_USE.md` |
| `npm ci` fails with a certificate or proxy error | Ask IT for the company npm mirror and use `-NpmRegistry` |
| Chatterbox runs out of graphics memory | Close programs that use the card, or use `--engine kokoro` |
| A voice misreads a word | `say` with the word in plain English, or `"take": 2` |
| Old pictures or sound | Delete `output/<name>`. Delete `cache` to record every voice again |

Time to expect on a mid-range PC: check 5 seconds; draft about 2 to 3 seconds for each second of film; finished film 4 to 5 seconds for each second. Chatterbox recording comes on top.
