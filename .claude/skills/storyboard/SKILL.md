---
name: storyboard
description: Turn a brief, notes or a document into a narrated explainer video (16:9) with this kit. Use when the user asks for a storyboard, explainer, animation, video or film about a topic. For a customer, client, employee or process journey, use the journey skill instead.
---
1. Read `guides/storyboards.md` and `guides/craft.md`. For custody topics read `guides/custody-stories.md`. Skim `storyboards/settlement.json` as the model.
2. From the brief, settle the audience, the one thing they should remember, and the length (default 90 seconds, `wide`; 30 to 60 seconds, `short`). List any fact you need and do not have. Ask for those in one message.
3. Reply with:
   - one line for the visual idea that carries the film
   - a table: scene, type, what is seen, narration, voice and tone
   - words and estimated length (2.3 words a second)
   - anything invented, and how it is labelled
   Then stop and wait for the OK.
4. After the OK: write `private/<name>.json`, run `python kit.py frames private/<name>.json`, open `frames.jpg`, and judge it with the list at the end of `guides/craft.md`. Fix and repeat until the check is clean and you would sign off every scene.
5. If one idea deserves it, build one custom scene (`guides/custom-scenes.md`) rather than settling for a list.
6. Run `draft`, show the user, then `render`.
7. Report: the file, its length, what you changed from the plan, and what only the user can judge (how it sounds, names, tone, approval).
