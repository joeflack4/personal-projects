# Making games, for people who already make software

This guide teaches video game creation to an experienced software engineer who has never made a game. The running example is
[Speech Craft](https://github.com/joeflack4/speech-craft), a block world with multiplayer and a talking helper that builds what you ask for.

![Speech Craft: a house, a waterfall, another player, and the helper Pip answering a request](https://raw.githubusercontent.com/joeflack4/speech-craft/main/docs/screenshots/helper-scene.jpg)

You already know most of the hard parts: state, networks, testing, performance, shipping. The new parts are a program that must
finish its work 60 times a second, some geometry, and a goal that is a feeling rather than a requirement.

```mermaid
flowchart LR
  A["1 How games differ"] --> B["2 The landscape"]
  A --> C["3 Graphics"]
  C --> D["4 Voxel worlds"]
  D --> E["5 Terrain"]
  D --> F["6 Player and feel"]
  F --> G["7 Multiplayer"]
  E --> H["8 The talking helper"]
  G --> H
  F --> I["9 UI, audio, art"]
  D --> J["10 Performance"]
  B --> K["11 Shipping"]
  H --> L["12 Learning path"]
  J --> L
  K --> L
```

## Chapters

| # | Chapter | What it answers |
|---|---|---|
| 1 | [How games differ from the software you know](01-how-games-differ.md) | What is a game loop, and why does 16.6 ms matter? |
| 2 | [The landscape](02-the-landscape.md) | Engine, framework or neither? Why Three.js here? |
| 3 | [3D graphics in one chapter](03-3d-graphics.md) | How does a list of numbers become a picture? |
| 4 | [Voxel worlds](04-voxel-worlds.md) | How do you draw a million blocks? |
| 5 | [Procedural terrain](05-procedural-terrain.md) | How does one number become a landscape, and "a house" a function? |
| 6 | [Player, physics and feel](06-player-physics-and-feel.md) | How do you walk, collide, aim, and make it feel good? |
| 7 | [Multiplayer](07-multiplayer.md) | Who is right when two computers disagree? |
| 8 | [The talking helper](08-the-talking-helper.md) | How does a sentence safely become blocks? |
| 9 | [UI, audio and art](09-ui-audio-and-art.md) | How do you make it look and sound good on a small budget? |
| 10 | [Performance and debugging](10-performance-and-debugging.md) | Why is it stuttering, and how do you test a game? |
| 11 | [Shipping](11-shipping.md) | Web, Windows, Steam, tablets, and children's rules |
| 12 | [A learning path](12-learning-path.md) | What to do next, week by week, plus a glossary |

## How to read it

**The 1-hour path.** Read chapter 1, then the "What you'll understand" list and figures in chapters 3, 4 and 6, then all of chapter 8.
That gives you enough vocabulary to read the Speech Craft code and to discuss changes to it.

**The full path.** Read in order, about one chapter per sitting, and do at least one "Try it" exercise each time. Reading about game feel
teaches little; changing the gravity constant and jumping teaches a lot. Chapter 12 has a 4-week plan.

Chapters also stand alone, so you can jump to a question. Unfamiliar words are in the [glossary](12-learning-path.md#glossary).

## About the code

- Snippets are simplified for teaching. Where a snippet differs from what Speech Craft does, the text says so.
- Speech Craft is young and changes quickly. The guide names packages and concepts first, and files only where they help. If a file has
  moved, search for the function name.
- The packages are [`packages/shared`](https://github.com/joeflack4/speech-craft/tree/main/packages/shared) (rules both sides use), [`packages/client`](https://github.com/joeflack4/speech-craft/tree/main/packages/client) (what you see), [`packages/server`](https://github.com/joeflack4/speech-craft/tree/main/packages/server) (the world everyone
  shares), [`packages/effects`](https://github.com/joeflack4/speech-craft/tree/main/packages/effects) (the helper's decisions) and `desktop` (the Windows wrapper).
