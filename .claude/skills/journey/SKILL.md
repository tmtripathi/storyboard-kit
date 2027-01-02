---
name: journey
description: Map a journey and turn it into a narrated storyboard or film with this kit. Use when the user asks for a customer, client, user, employee or onboarding journey, a journey map, an experience from start to finish, or the journey of a trade, payment or request, with or without the word storyboard.
---
Follow the `storyboard` skill, including its stop for the OK, with these differences.

## 1. Settle the journey first
Work these out from the brief or the source. Ask for what is missing in one message.
- **Who** makes the journey, and what they want at the end. One person or one item, not "clients".
- **Where it starts and ends**, in their terms: "needs an account" to "first trade", not our department's part of it.
- **Stages:** 3 to 6, named with what they do ("Ask", "Wait"), not our process names.
- **For each stage:** what they do, who or what they deal with, how it feels, what goes wrong, what happens behind the scenes.
- **The low point**, and **the change** that fixes it. No agreed change? End on the question, and do not invent a fix.
- **How we know:** survey, complaints, interviews, or the team's own view.

## 2. Is it a person or a thing?
- **A person** has feelings: use the journey map, `scenes/journey.js`.
- **A trade, payment or document** has none: no faces. Use `gates3d` or `flow` for the route, `timeline` for the clock, `balance3d` for a break. Follow one item all the way.

## 3. Show the map with the plan
Put this table above the scene table, and wait for one OK on both:

| Stage | They do | They deal with | Feels | Goes wrong | Behind the scenes | Evidence |
|---|---|---|---|---|---|---|

Mark every guess "to confirm". If the user wants only the map, stop here.

## 4. Scenes that work
Copy `storyboards/journey.json`. Six or seven scenes, 45 to 90 seconds:
1. `statement`: who they are and what they need
2. `custom` map: the whole journey, one stage at a time
3. `custom` map with `focus`: the low point
4. `compare`: what they see, and what happens here
5. `custom` map with `next`: the same journey after the change
6. `statement`: the promise, in under ten words

For a reel, keep 2, 3 and 5, with at most 5 stages.

The fields of the map are at the top of `scenes/journey.js`. Give `items` one phrase from the narration for each stage, in order, plus one more for the change when you use `next`. Keep stage names, order and feelings identical in every map.

## 5. Take care
- `feel` is a word, not a score. Add a `note` that says whose view it is, such as "Team's view, not survey results". Real survey figures go in a `line` or `bars` scene with `source`.
- Say `next` is a plan until it has happened.
- Invented people need the `badge`. Real clients and staff are never named.
- Styles that suit: `corporate`, `whiteboard`, `playful` for a reel. Avoid `newsroom`, where the happy faces are red.
