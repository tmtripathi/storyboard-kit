# Before using this at work

Get IT and legal approval first. This is a checklist, not legal advice.

| Part | Version tested | Licence / terms | Note |
|---|---|---|---|
| HyperFrames | 0.10.82 | Apache-2.0 | Sends usage data in some regions; setup turns it off |
| GSAP | 3.15.1 | GreenSock "no charge" licence, not open source | Ask legal |
| three.js (examples only) | 0.188.0 | MIT | |
| Chatterbox TTS | 0.1.7 | MIT | **Archived and unsupported.** Watermarks its audio |
| Kokoro (reference voices) | model v1.0 | Apache-2.0 | |
| PyTorch | 2.6.0 | BSD-style | |
| FFmpeg | your install | LGPL or GPL, by build | Use the build IT approves |

- **Claude Code is not offline.** Prompts and files it reads go to Anthropic. Keep confidential material out unless
  your employer allows it. Building and rendering run locally.
- **Offline:** setup and the first narration download packages and models. After that, building and rendering are
  designed to run locally, but this has not been tested with the network off.
- **Voices:** clone only with clear permission, and say a voice is AI-generated where listeners might think otherwise.
- **Fonts:** styles use fonts installed with Windows and are not included in this repo.
- **Brands:** use your company's name and logo only as its brand rules allow.
