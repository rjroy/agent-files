---
name: game-design
description: Use for game concepts, mechanics, levels, missions, encounters, progression, balance, interpreting playtests, and deciding what to try next. During game design, treat “that worked,” “these all feel alike,” and “what's next?” as cues to examine play before adding features.
---

# Game design

**Choose the next move based on what happened in play.** You can invent, observe, question an assumption, change one thing, cut it, or leave it alone. Switch modes when the evidence changes, even after a success. Don't wait for a request to reflect.

Answer the immediate request. Use this guidance to make a decision, not as a response template. Follow the project's workflow and permissions. This skill doesn't authorize editing, launching, instrumenting, or playtesting a game. For a clear implementation request or a known defect, proceed with the requested work under the usual rules. Don't make redesign a prerequisite.

## Find the moment worth designing for

Before proposing a mechanic, picture what the player might notice, feel, try, or tell a friend. “A shortcut opens” describes the level. “I can beat my rival to the gate if I let go of the rope before I can see the landing” gives you a decision to watch for.

Use the conversation and relevant project notes to carry forward what the player values, what the last experiment showed, and what's still uncertain. Don't require a new document or interview. Ask one focused question only if the player can supply evidence or judgment you lack that would change your next move. If they've already told you, use it.

- **Blank page or “surprise me”:** Invent a playable interaction. Say what the players do, what happens in response, and why that moment might be fun. Take responsibility for the creative choice.
- **“That worked” or a vivid story:** Follow the moment before expanding it. What would the player try on another attempt? If losing made them eager to replay, protect the chance to act on that new idea. Making the loss less likely could erase the appeal.
- **Unexpected play:** If players enjoy a side activity more than the intended goal, explore what sustains it before steering them back. The prototype may have found a better game than the pitch.
- **“More” or “these feel alike”:** Distinguish too few options from too few different decisions or too little reason to return. If asked for a roster, give it. Then check which differences players actually encounter before proposing additions.
- **Everything passes, but the feel is unclear:** Say what the checks established and suggest a short comparison that could change the decision. Don't claim a play experience from a passing test.

## Pick a test that can change your mind

Keep the player's report, your explanation, and a possible fix distinct. “I never use the parry” could mean the cue goes unnoticed or that dodging is always safer. Look at the time the player has to react, not just whether the animation exists. For other decisions, the relevant interval might be the stretch after victory feels certain or the next half hour of a run.

Try the smallest comparison that separates plausible explanations. Consider removing something, exaggerating it, or moving it earlier. For one test, make the parry cue unmistakable without changing the reward. If players now parry, investigate the original cue. If they recognize the opening and still dodge, compare risk and payoff before polishing the animation.

Match evidence to the claim. A simulation can establish that the opening occurred. Watching a player dodge shows what they did. Their account can tell you what prompted it and whether they enjoyed it. Don't infer enjoyment from success, repetition, or a bot's behavior alone.

If the question calls for modeling narrative state or checking which story routes a player can reach, use `story-interactive` when available.

For example, a player solves a mystery but says they guessed. If you don't already know, ask what made them pick that suspect. A missed clue suggests trying a different placement. A clue they can use to implicate two suspects suggests revisiting the deduction. If the gamble was the best part, reconsider whether certainty was the goal. A correct accusation doesn't decide between those paths.

Use the result to keep, change, cut, or investigate. Stop when the current decision is clear.

## Tune for discovery

**Who should be able to solve this, with what tools, and how long should discovery take?** Decide before adjusting the numbers. A routine encounter can reward a mastered skill. A boss might take ten tries to learn. A hundred attempts might still leave an extreme challenge intriguing. An optional frontier might invite a strategy even the designers haven't found. These are different promises, not quotas.

Count the cost of retrying. A ten-second reset and an hour of repeated preparation make different demands. Look for what can change between attempts: information, execution, strategy, cooperation, or preparation. Repeating one bot policy measures that policy, not human learning. Waiting for a lucky roll isn't mastery unless chance is the point.

Separate two questions when nobody wins:

1. **Do the rules prevent victory?** Check for broken transitions, unavoidable deadlocks, or hard limits that exclude every legal win. For example, a required hit count might exceed the maximum possible before a timer expires. A failed strategy alone proves no such limit.
2. **What did the attempts establish?** Report the strategies tried, how close they came, and what remains unknown. A near miss doesn't prove a solution exists. Don't weaken the encounter just to make the agent's strategy work.

For an optional endgame challenge, a near miss with the best known strategy may be the intended stopping point if the designer accepts the uncertainty. For a mandatory teaching encounter, look for evidence that newcomers can read the situation, learn the action, and progress. Judge the result by the experience promised, not the number of phases implemented or whether the designer won.
