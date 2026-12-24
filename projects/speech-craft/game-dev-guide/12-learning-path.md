# 12. A learning path

**What you'll understand after this**

- What to practise first, and in what order
- When to leave Speech Craft and make something tiny
- Which books, sites and talks are worth your time
- What the words mean

## Four weeks inside Speech Craft

Each exercise is an evening or two. Every one changes something you can see, and touches a different part of the code.

```mermaid
flowchart LR
  W1["Week 1: look and feel"] --> W2["Week 2: the world"]
  W2 --> W3["Week 3: the helper"]
  W3 --> W4["Week 4: ship a change"]
  W4 --> T["Then: a tiny game of your own"]
```

**Week 1: look and feel.** Read chapters 1, 3 and 6.

1. *Add a block type.* Append it to `BLOCKS` in [`packages/shared/src/blocks.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/src/blocks.ts), never in the middle. Choose its three colours, put it in the `hotbar` list in [`packages/client/src/main.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/main.ts), and place it. You'll learn how data drives rendering.
2. *Tune movement.* Change gravity, jump and speed until you prefer yours. Write down why.
3. *Add a sound* for placing a block.

**Week 2: the world.** Read chapters 4 and 5.

1. *Change the terrain.* Make islands, then something you haven't seen before.
2. *Add a biome.* It needs a rule in `biomeAt`, a surface block, and its own chance of trees.
3. *Add a structure generator,* such as the archway in chapter 5 or a bench. The existing tests pick it up by themselves once it is in `STRUCTURES`.

**Week 3: the helper.** Read chapters 7 and 8.

1. *Let the helper build it.* Add your structure to the catalogue and ask for it in five phrasings.
2. *Add a new action,* such as "make it rain" or "launch fireworks". It has to reach every player, so you'll touch the protocol.
3. *Add an expression* to the avatar, with its own trigger.

**Week 4: ship a change.** Read chapters 9 to 11.

1. *Profile* a long walk and fix the worst thing you find.
2. *Playtest* with two people. Fix the first thing that confused both.
3. *Release* a build and write three sentences about what changed.

## Then make something tiny, from scratch

Working in an existing game teaches you techniques. Finishing one of your own teaches you design, and what "done" costs. Make it far smaller than you think you should: one screen, one mechanic, one weekend.

Good first games are Pong, Breakout, Flappy Bird, or a falling-block puzzle. Their design is already solved, so you can put your attention on building. The [20 Games Challenge](https://20_games_challenge.gitlab.io/) lists more in a sensible order. Try one in Godot, to feel what an engine adds.

Finish means sound, a title screen, a way to restart, and one other person playing it. That last tenth is where most of the learning is.

After that, join a game jam on itch.io. A deadline and a theme cure most bad habits, such as writing an engine instead of a game.

## Books, sites and talks

**Start with these three**

- [Game Programming Patterns](https://gameprogrammingpatterns.com/) by Robert Nystrom. Free online. Written for people who can already program.
- [Red Blob Games](https://www.redblobgames.com/). Interactive explanations of noise, grids, pathfinding and more. The best teaching material in the field.
- [Three.js manual](https://threejs.org/manual/). Read the fundamentals, then the voxel pages.

**Going further**

- [Three.js Journey](https://threejs-journey.com/), a paid video course, and [Discover three.js](https://discoverthreejs.com/), a free book
- [LearnOpenGL](https://learnopengl.com/), to understand graphics properly; the ideas carry over from OpenGL to WebGL
- [MDN game development](https://developer.mozilla.org/en-US/docs/Games), for browser-specific matters
- [Gaffer On Games](https://gafferongames.com/post/fix_your_timestep/), on time steps and networking
- [Game Engine Architecture](https://www.gameenginebook.com/) by Jason Gregory, as a reference

**Design**

- [The Art of Game Design](https://www.schellgames.com/art-of-game-design) by Jesse Schell. Questions to ask about any game.
- [Juice it or lose it](https://www.youtube.com/watch?v=Fy0aCDmgnxg) and [The art of screenshake](https://www.youtube.com/watch?v=AJdEqssNZ-U), two talks on feel
- [GDC Vault](https://gdcvault.com/), conference talks by working developers, many of them free

## Glossary

| Term | Meaning |
|---|---|
| AABB | Axis-aligned bounding box: a box that never rotates, used for simple collisions |
| Accumulator | Stored real time, waiting to be spent on fixed simulation steps |
| Ambient occlusion | Darkening of corners and creases, where less light arrives |
| Amplitude | How tall the bumps are in a layer of noise |
| Atlas | One image holding many smaller textures |
| Authoritative server | The server whose version of events is the truth |
| Back-face culling | Not drawing triangles that face away from the camera |
| Batching | Merging many small meshes into one draw call |
| Biome | A region with its own look and rules |
| Catalogue | Speech Craft's fixed list of actions the helper may choose from |
| Chunk | A fixed-size section of the world, loaded and drawn as a unit |
| Client-side prediction | Showing the result of your own input before the server confirms it |
| Coyote time | A short grace period for jumping after leaving an edge |
| Culling | Skipping things that can't be seen |
| DDA | An algorithm that visits each grid cell along a line, in order |
| Delta time | Seconds since the last update |
| Depot | A set of files that Steam delivers to players |
| Depth buffer | The distance of the nearest thing drawn so far, for each pixel |
| Determinism | Same inputs, same outputs, every time |
| Draw call | One instruction from the CPU to the GPU to draw something |
| Ducking | Lowering one sound while another plays |
| Easing | Changing speed smoothly instead of moving evenly |
| fBm | Fractal Brownian motion: several octaves of noise added together |
| Fixed timestep | Simulating in equal slices of time, whatever the frame rate |
| FOV | Field of view: how wide the camera sees |
| Fragment shader | The GPU program that chooses each pixel's colour |
| Frame | One complete image, and the work done to make it |
| Frustum | The cut-off pyramid of space that the camera can see |
| Game feel | How responsive and satisfying the controls are |
| Game loop | Read input, update, render, repeat |
| Greedy meshing | Merging matching neighbouring faces into large rectangles |
| Heightmap | One ground height for each column |
| HUD | Heads-up display: information drawn over the game |
| Instancing | Drawing many copies of a mesh in one call |
| Interpolation | Finding values between two known ones |
| Kinematic | Moved by code, not by simulated forces |
| LOD | Level of detail: simpler versions of things far away |
| Material | How a surface looks: a shader and its settings |
| Mesh | A shape made of triangles |
| Noise | A repeatable function that looks random and changes smoothly |
| Normal | The direction a surface faces |
| Octave | One layer of noise in a sum |
| Pointer lock | Browser mode that hides the cursor and reports only movement |
| Procedural generation | Making content with code |
| Raycast | Finding the first thing along a line |
| Reconciliation | Correcting a prediction once the server answers |
| Referent | What a word such as "this" or "here" points to |
| Render distance | How far away the world is drawn |
| Scene graph | A tree of objects positioned relative to their parents |
| Seed | The number from which a world is generated |
| Shader | A small program that runs on the GPU |
| Snapshot | The state of things at one moment, sent by the server |
| Tick | One step of the simulation, or one server update |
| Tunnelling | Passing through a thin wall by moving too far in one step |
| UV | Coordinates on a texture |
| Vertex | A corner point of a triangle, with its data |
| Voxel | A cell in a 3D grid |
| Z-fighting | Flicker between two surfaces at almost the same depth |

## Try it

1. Choose a week 1 exercise and do it today. Don't read another chapter first.
2. Put a date in your calendar for the tiny game.

Previous: [Shipping](11-shipping.md) | [Contents](README.md)
