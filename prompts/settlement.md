Make a narrated 1080p video, about 90 seconds, about why trades fail to settle. Design it yourself: I am comparing
what different models produce, so do not open or copy anything in examples/.

TOOLS (run setup.ps1 first; you are in the storyboard-kit folder; install nothing large without asking)
- Work only in output/settlement.
- HyperFrames, GSAP and three.js: node_modules
- Expressive voices: .venv-expressive (Chatterbox; uses an NVIDIA card if setup ran with -Gpu)
- Preset reference voices: .venv (Kokoro). See engine/build.py for how the two are used together.
- My own voice: my-voice/me.m4a, for the opening, client advice and close. If it is missing, use a preset voice and tell me.
- HyperFrames skill guides, if useful: https://github.com/heygen-com/hyperframes (skills folder)
- Set DO_NOT_TRACK=1 for every HyperFrames command.

CONTENT
The custodian is called BAT. It is fictional and the percentages are illustrative; say so on screen throughout.
1. Opening question: why do some trades fail, and what can we do with our clients to stop it?
2. The journey: instruction, matching, positioning, settlement.
3. Causes: late or missing instruction 28%, details do not match 24%, securities short 19%, cash or credit
   shortfall 12%, outdated account details 11%, other 6%. Show that client instruction problems are 63%.
4. A worked break: our client instructs 10,000 shares, the counterparty 1,000, with outdated account details.
5. Real-time detection: match status, time to cut-off, securities and cash not in place, details that differ from
   records, repeat offenders.
6. What we fix ourselves (our own booking or formatting errors, re-send rejected messages, chase the counterparty,
   move holdings between linked accounts, partial settlement or borrowing if pre-agreed) and when we go to the
   client (quantity, price or date differs; instruction missing; funding needed; securities not delivered in;
   account details need confirmation).
7. Client advice: instruct on trade date, keep account details current, fund early, agree standing permissions,
   answer queries quickly.
8. Close: prevent, detect, fix.

VOICES AND TONES
Mix at least three voices. Warm for the opening and advice, tense for the break, calm and confident for the fixes.

VISUALS
Make it as impressive as you can while staying readable and professional: workflows and decision paths, at least
two real 3D scenes, purposeful transitions. Captions match the narration.

PROCESS
Show me the scene list and narration first and wait for my OK. Then build, run the HyperFrames check, look at a
frame from every scene, fix overlaps and clipped text, render, and tell me what you could not verify.
