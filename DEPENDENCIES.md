# Dependencies and models

Nothing below is stored in this repo. `setup.ps1` downloads it, or it downloads on first use.

| Item | Version | Where from | Fetched by | Licence |
|---|---|---|---|---|
| HyperFrames | 0.10.82 | https://github.com/heygen-com/hyperframes (npm) | setup | Apache-2.0 |
| GSAP | 3.15.1 | https://github.com/greensock/GSAP (npm) | setup | GreenSock no-charge licence |
| three.js | 0.188.0 | https://github.com/mrdoob/three.js (npm) | setup | MIT |
| Chrome headless shell | chosen by HyperFrames | Google, via HyperFrames | first render | Chrome terms |
| Kokoro model and voices | v1.0, about 330 MB | https://github.com/thewh1teagle/kokoro-onnx | setup | model Apache-2.0 |
| kokoro-onnx | 0.7.0 | PyPI | setup | MIT |
| Chatterbox TTS (code) | 0.1.7 | https://github.com/resemble-ai/chatterbox (PyPI) | setup | MIT, archived |
| Chatterbox model weights | from Hugging Face | https://huggingface.co/ResembleAI/chatterbox | first narration | see model page |
| PyTorch | 2.6.0 (CUDA 12.4 with -Gpu) | https://pytorch.org | setup | BSD-style |
| Python | 3.11 for voices | fetched by uv | setup | PSF |
| FFmpeg | your own install | https://ffmpeg.org | you | LGPL or GPL |

Style guides in `styles-library/` are copies of text files, with their licences beside them.
