Make a narrated 1080p video, about 100 seconds, that explains securities custody. Design it yourself: I am comparing
what different models produce, so do not open or copy anything in examples/.

TOOLS (run setup.ps1 first; you are in the storyboard-kit folder; install nothing large without asking)
- Work only in output/custody.
- HyperFrames, GSAP and three.js: node_modules
- Expressive voices: .venv-expressive (Chatterbox; uses an NVIDIA card if setup ran with -Gpu)
- Preset reference voices: .venv (Kokoro). See engine/build.py for how the two are used together.
- My own voice: my-voice/me.m4a, for the opening and the close. If it is missing, use a preset voice and tell me.
- HyperFrames skill guides, if useful: https://github.com/heygen-com/hyperframes (skills folder)
- Set DO_NOT_TRACK=1 for every HyperFrames command.

CONTENT
The custodian is called BAT. It and every figure are fictional; say so on screen throughout.
1. Hook: trillions in assets move around the world. Who keeps them safe?
2. What custody is: safekeeping of financial assets for investors.
3. What goes wrong when one record, trade or payment breaks, and how a good custodian prevents it.
4. Core services: settlement, income collection, corporate actions, reporting.
5. A trade step by step: delivery versus payment.
6. Assets under custody today, US$ trillion: Peer A 48, Peer B 42, BAT 31, Peer C 27.5, Peer D 19.
7. BAT over 2022 to 2026: 20, 22.4, 25.1, 28, 31 (up 55%).
8. The same five years for all: Peer A 38, 40, 42.5, 45, 48. Peer B 34, 35.5, 37, 39.5, 42.
   Peer C 22, 23, 24.5, 26, 27.5. Peer D 14, 15, 16.5, 17.5, 19. BAT passes Peer C in 2024.
9. Capabilities beyond scale (network, technology, settlement, servicing, data, client service), out of 10:
   BAT 9.4, 8.2, 8.6, 8, 8.4, 7.8. Peer average 7, 7, 8, 7.5, 6.5, 7.
10. Close: custody is quiet work, and everything else depends on it.

VOICES AND TONES
Mix at least three voices and vary the tone to suit each scene: calm for definitions, tense for the failure,
excited for growth, quiet for the close.

VISUALS
Make it as impressive as you can while staying readable and professional: animated charts, flow diagrams, at least
two real 3D scenes, purposeful transitions. Captions match the narration.

PROCESS
Show me the scene list and narration first and wait for my OK. Then build, run the HyperFrames check, look at a
frame from every scene, fix overlaps and clipped text, render, and tell me what you could not verify.
