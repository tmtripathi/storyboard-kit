# What the kit uses, and its licences

Checked on 31 December 2026 from the licence each installed package declares. Versions are pinned.
"Show legal" marks anything other than a plain permissive licence. Nothing here needs an account or payment.

## In this repository
| Item | Licence |
|---|---|
| The kit's own code, guides, scenes and storyboards | MIT (`LICENSE`) |
| Fonts in `engine/fonts`: Archivo Black, Caveat, EB Garamond, Inter, JetBrains Mono, Nunito, Oswald | SIL Open Font Licence 1.1 (texts beside the fonts) |
| `styles-library/videowright` style guides, from github.com/scosman/videowright | MIT (text beside them) |

## Always installed (npm)
| Item | Version | Licence | Note |
|---|---|---|---|
| HyperFrames | 0.10.82 | Apache-2.0 | Films the page. Ships GSAP (on its own and inside its editor, `dist/studio`) and Pixabay sounds, which are **not** open source: setup deletes all three |
| three.js | 0.188.0 | MIT | 3D |
| puppeteer-core | 25.19.0 | Apache-2.0 | Drives the browser for checks |
| sharp (through HyperFrames) | 0.35.6 | Apache-2.0, with libvips under LGPL-3.0 | Show legal |
| About 75 smaller packages | `package-lock.json` | MIT, Apache-2.0, ISC, BSD, 0BSD, CC0 | |

## You provide
| Item | Licence | Note |
|---|---|---|
| Node.js, Python | MIT, PSF | |
| FFmpeg with libx264 | GPL | Show legal. An LGPL-only build cannot write the MP4 |
| Microsoft Edge or Chrome | Vendor terms | Not open source, but already on the PC. Chromium (BSD) also works |
| Windows voices | Part of Windows | Not open source. Only used when no other engine is ready |

## With `-Voices kokoro`
| Item | Version | Licence | Note |
|---|---|---|---|
| Kokoro model and voices | v1.0 | Apache-2.0 | |
| kokoro-onnx, onnxruntime | 0.7.0, 1.32.0 | MIT | |
| phonemizer, eSpeak NG | 3.6.0, 0.2.4 (loader) | **GPL-3.0** | Show legal. Turns text into sounds |
| soundfile, numpy | 0.14.0, 2.6.0 | BSD-3-Clause | libsndfile inside is LGPL-2.1 |

## With `-Voices expressive`
| Item | Version | Licence | Note |
|---|---|---|---|
| Chatterbox, code and model | 0.1.7, revision `5bb1f6e` | MIT | **No longer maintained by its authors** |
| Perth (inaudible watermark) | 1.0.1 | MIT | |
| PyTorch, torchaudio | 2.6.0 | BSD | |
| transformers, diffusers, s3tokenizer, gradio | 5.2.0, 0.29.0, 0.3.0, 6.8.0 | Apache-2.0 | gradio is installed but never started |
| pykakasi | 2.3.0 | **GPL-3.0** | Show legal. For Japanese text, which the kit does not use |
| soxr | 1.2.0 | LGPL-2.1 | Show legal |
| certifi, orjson, tqdm | | MPL-2.0 in part | |
| uv | 0.14.0 | MIT or Apache-2.0 | Installer only |
| NVIDIA CUDA libraries, only with `-Gpu` | 12.4 | **NVIDIA terms, not open source** | Show legal, or leave out `-Gpu` |

## Left out on purpose
- **GSAP:** free, also for commercial use, but under Webflow's own [licence](https://gsap.com/community/standard-license/), which is not open source and bars its use in some no-code animation tools. The kit has its own small animation core instead (`engine/web/core.js`).
- **Remotion:** companies need a paid licence.
- **Motion Canvas:** open source, but a second way of filming with no clear gain here.
- **Music and sound effects:** no source with a licence cleared for company use. Add your firm's own if it has some.
- **Voice engines with non-commercial models.** Check the model's licence as well as the code's before adding any.

## Alternatives to Chatterbox, for when it stops working
Looked at in December 2026, not tested in this kit.

| Engine | Licence | Trade-off |
|---|---|---|
| Kokoro (already here) | Apache-2.0 | Dependable and fast, but no tones and no copy of your voice |
| Pocket TTS | Code MIT, model CC-BY-4.0 | Small and runs on any processor. Voice copying needs a model behind a Hugging Face login |
| Qwen3-TTS | Apache-2.0 | More expressive, but 2.5 GB and heavy for a 4 GB card |
