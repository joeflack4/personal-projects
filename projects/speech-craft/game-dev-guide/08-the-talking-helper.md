# 8. The talking helper: from a sentence to world edits

**What you'll understand after this**

- The "user, agent, app effects" pattern
- Why the helper chooses from a fixed list instead of writing blocks or code
- How "here" and "this" get a meaning
- When to use rules, a decision model or a language model
- How to guard a helper that children talk to
- How a few poses make it seem attentive

## The pattern

Someone says what they want. Something decides what that means. The app changes. The pattern isn't special to games: it's the same for a chart tool, a calendar or an admin console. The [companion report](../agent-app-effects-report.md) compares the frameworks for it. This chapter shows how it works in a game.

![The helper's pipeline from speech to world edits](img/helper-pipeline.svg)

In Speech Craft, [`packages/effects`](https://github.com/joeflack4/speech-craft/tree/main/packages/effects) makes the decisions and knows nothing about blocks. The game gives it a list of possible actions and things to point at. It returns chosen actions. The server carries them out, then hands back the results so the reply can be written: **decide, execute, reply**. The two meet in [`packages/server/src/agent/index.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/server/src/agent/index.ts).

This is one request in the game, with the panel that shows each decision (press F4):

![A request for a lamp post, with a table of the decisions made](https://raw.githubusercontent.com/joeflack4/speech-craft/main/docs/screenshots/decision-trace.jpg)

Read the table from top to bottom. Fixed patterns, then Jev, check the message. Code finds one step in it. Jev picks `add_feature`, then `lamp_post`, then size 1 for "little". Code works out "by the house". A language model writes the reply, and Jev checks that too. It took 1.7 seconds and about $0.00018.

## Why a fixed list

You could ask a language model for the blocks, or for code that places them. Compare the options:

| The model writes | Speed and cost | What can go wrong |
|---|---|---|
| Every block, as a list | Hundreds or thousands of tokens | Missing doors, floating walls, wrong place |
| Code, which you run | Medium | Anything at all, including security holes |
| One action name and a few parameters | A handful of tokens | It picks the wrong item from your list |

The third has the only failure you can live with, and you can undo it.

This is the idea of an API. You wouldn't let a stranger run SQL on your database. You'd give them endpoints with typed parameters. Speech Craft's list, called the **catalogue**, is in [`packages/shared/src/catalogue.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/src/catalogue.ts). It has actions such as `build_structure`, `add_feature`, `move_object`, `remove_object`,
`set_time` and `undo_last`. Every parameter has one of four kinds:

```mermaid
classDiagram
  class ActionSpec {
    id
    title
    description
    examples
    params
  }
  class ParamSpec {
    kind
    label
  }
  class Choice {
    options
  }
  class Score {
    min
    max
  }
  class Flag {
    default
  }
  class Ref {
    refType
  }
  class Candidate {
    id
    label
    focused
    distance
  }
  ActionSpec --> ParamSpec : has several
  ParamSpec <|-- Choice
  ParamSpec <|-- Score
  ParamSpec <|-- Flag
  ParamSpec <|-- Ref
  Ref --> Candidate : must name one
```

- **Choice:** one of a list, such as the structure or the material.
- **Score:** a whole number in a range, such as size 1 to 5.
- **Flag:** yes or no.
- **Ref:** one of the things that exist right now, such as a tree nearby.

Every question about a request is now multiple choice. The richness comes from combining them: 17 structures, 13 materials and 5 sizes are over a thousand buildings before you count position.

`validateCall` checks each result before anything runs: known action, known option, number in range, reference that exists. The model's output is treated as user input, because that's what it is.

The cost is the ceiling. If it isn't in the catalogue, the helper can't do it. A good helper says so and offers something near. A log of requests that matched nothing is the best to-do list you'll ever get.

## "Here" and "this"

People point with words. A language model can't see the screen, so the game must supply the meaning. These pointing words are **referents**, and there are two sources.

**Where you're looking.** When you speak, the client sends your position, your direction and the raycast hit ([chapter 6](06-player-physics-and-feel.md)). "Here" is the empty cell in front of the block you're aiming at.

**What exists.** The world is only block ids. Nothing in the data says "this is a house". So the server keeps an **objects registry** ([`packages/server/src/state.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/server/src/state.ts)): when the helper builds something, it records what it was, where, which blocks it covers, and what was there before. That last part is what makes "move" and "undo" possible. Trees that grew with the terrain aren't in it, so Speech Craft finds them on demand:
`detectTree` in [`packages/shared/src/detect.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/src/detect.ts) starts at the block you look at and spreads through touching logs and leaves.

Both become **candidates**: short descriptions with an id, a label and a distance, plus a mark on the one in focus. `buildContext` in [`packages/server/src/context.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/server/src/context.ts) makes the list, including places such as "to the player's left", "next to the house" and, if there is any nearby, "by the water". The model never sees a coordinate. It picks a candidate's id, and code looks up the rest. Models are poor at arithmetic and good at choosing.

## Who decides

The same question can go to three kinds of **decider**:

| Decider | Good at | Weak at |
|---|---|---|
| **Rules** (word matching) | Free, instant, works offline, predictable | Unusual phrasing |
| **Decision model** (Speech Craft uses TypeSafe's Jev) | Picking from set options quickly and cheaply, with a probability | Anything open-ended, such as conversation |
| **Language model** (LLM) | Odd phrasing, small talk, replies | Slower, costs more, less exact |

`DeciderChain` in [`packages/effects/src/decider.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/effects/src/decider.ts) asks them in order. What one can't answer goes to the next, and an answer that isn't among the options is dropped. A decider that keeps failing is rested for 30 seconds, which you'll recognise as a circuit breaker. In Speech Craft the order is Jev, then a language model hosted by Hugging Face, then the rules. The rules come last because they can't be
unreachable. The helper gets simpler when the network fails, and doesn't stop.

A probability is useful. High: act. Low: ask "did you mean the tree or the house?" In a game, prefer acting when undo is easy. A wrong pond is funnier than a questionnaire. Be stricter before deleting things: in the catalogue, `minProbability` is 0.6 for `remove_object`.

One request can hold several: "build a house and put a pond next to it". A step before the choice splits it, so each part is a simple question.

## Guards

For an audience that includes children:

- **Check what comes in.** Is it safe, and is it about the game or friendly chat? Decline the rest kindly, in character. Speech Craft runs fixed patterns first, which nobody can talk their way past, and then asks a model.
- **Check what goes out.** Filter the reply too. A harmless question can get a bad answer.
- **Check what players write to each other.** Names and chat need it as much as the helper does. Speech Craft runs the same fixed patterns over both.
- **Keep instructions apart from messages.** Text from players is data. "Ignore your rules" is just an odd sentence.
- **Limit the effect.** Cap blocks per action (20,000 here), requests per minute (20 per player) and model calls per day. These hold even when everything above fails. When Speech Craft's daily budget is used up, the helper carries on with rules and ready-made replies.
- **Say what really happened.** Write the reply after execution, from the results. Otherwise the helper announces a castle that was never built.
- **Say what it can't do.** Tell the model that writes replies exactly what the catalogue holds, or it will offer things the game can't do.

The strongest guard is the catalogue. A helper that has been completely fooled can still only build something from the list. Words are the remaining risk, which is why replies get their own check.

## Speech in and out

**Speech to text.** The browser's Web Speech API is free and needs little code, but not every browser supports it, and some send the audio to the browser maker's servers. Whisper is an open model you can host yourself: more private and more even across browsers, but it needs a server or a decent GPU. Newer browsers may also offer
on-device recognition. Speech Craft tries the browser first. Where that doesn't work, such as in the desktop app, it records the audio and sends it to its own server, which can run Whisper locally.

Use **push-to-talk**: hold a key, speak, release. It avoids working out who is talking to whom, and there's no always-on microphone to explain to parents. Show the text as it's recognised, so people can see what was misheard. Children's speech is recognised less accurately than adults', so keep typing available and make wrong guesses cheap.

**Text to speech.** The browser's `speechSynthesis` is free and starts quickly, and its voices vary by device. Hosted voices sound better, and cost money and time. Keep spoken replies to a sentence.

**Delay is the real design problem.** Recording, recognising, deciding and building may take one to three seconds. You can't remove it all, but you can fill it. That's the avatar's job.

## An avatar that pays attention

An avatar needs very little to seem alive. It needs to react at once and look at the right thing.

![The helper's states and expressions](img/avatar-states.svg)

It's a **state machine**, the same tool you'd use for an order or a payment:

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Listening: talk key pressed
  Listening --> Thinking: request sent
  Listening --> Idle: nothing heard
  Thinking --> Acting: action chosen
  Thinking --> Reacting: only a chat reply
  Thinking --> Reacting: refused or unclear
  Acting --> Reacting: result arrived
  Reacting --> Idle: after a few seconds
```

**Look-at** is the strongest trick. Turn the head towards a point in the world, a little each frame: `angle += difference * (1 - Math.exp(-speed * dt))`. While you talk, Speech Craft's avatar looks at you. While it thinks, it looks at whatever is under your crosshair. As soon as the pipeline knows what you mean, it sends a `focus` event, and the avatar turns and
flies towards that spot. The server waits until 0.6 seconds after that glance before it changes the world, so that people see the look before the build. If it looks at the wrong tree, you know at once that you've been misunderstood.

The states in the code are finer than in the diagram: [`packages/client/src/avatar.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/avatar.ts) has a mood for each feeling, such as happy, confused, excited and sorry.

Give people a way to hide the avatar. Some will find it charming, others in the way. Here it's the H key.

## Try it

1. Read `CATALOGUE` and write down ten things a child might ask for. Which match? What should happen for the others?
2. Add an action, such as `launch_fireworks` with a colour choice. Count the files you touch. That number measures the design.
3. Run with no model keys, so only the rules decide (the F4 panel shows who answered). Find five phrasings that fail.
4. Keep the F4 panel open and ask for ten things. Which stage makes the most mistakes? Where does the time go?
5. Say "move this" while aiming at nothing. Is the reply helpful?

## Go deeper

- [Report: user, agent, app effects](../agent-app-effects-report.md)
- [Web Speech API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API) and [SpeechRecognition](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition), with notes on support and on-device recognition
- [Whisper](https://github.com/openai/whisper) and [whisper.cpp](https://github.com/ggml-org/whisper.cpp), for running recognition yourself
- [State](https://gameprogrammingpatterns.com/state.html), from *Game Programming Patterns*

Previous: [Multiplayer](07-multiplayer.md) | [Contents](README.md) | Next: [UI, audio and art](09-ui-audio-and-art.md)
