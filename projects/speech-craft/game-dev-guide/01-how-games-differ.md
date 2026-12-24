# 1. How games differ from the software you know

**What you'll understand after this**

- What a game loop is, and how it differs from waiting for requests
- Why games talk about 16.6 milliseconds
- What delta time is, and why physics usually runs on its own fixed clock
- Why determinism is worth paying for

## A program that never waits

A web server is idle by default. A request arrives, you do some work, you respond, you go back to waiting. A React app is similar: an event
fires, state changes, the view re-renders.

A game doesn't wait. Even if you touch nothing, water moves, gravity pulls, other players walk past. So the program runs a **game loop**: read
input, update the world, draw the world, repeat. Each trip round the loop makes one **frame**, a single still image.

```mermaid
flowchart LR
  subgraph web["Request and response"]
    W1["Wait for a request"] --> W2["Do the work"] --> W3["Respond"] --> W1
  end
  subgraph game["Game loop"]
    G1["Read input"] --> G2["Update the world"] --> G3["Render a frame"] --> G1
  end
```

In a browser you don't write `while (true)`, because that would freeze the tab. You ask the browser to call you before the next screen refresh, with
`requestAnimationFrame`, and at the end of each frame you ask again. The event loop you know is still there. The game loop is a task that keeps
re-booking itself.

## The 16.6 ms budget

Most screens refresh 60 times a second, so a new image is needed every 1000 / 60 = 16.6 ms. Input, simulation and drawing must all fit in that. Many
screens now run at 120 or 144 Hz, which leaves 8.3 or 6.9 ms.

![Three frames against a 60 Hz screen, the third one too slow](img/game-loop-timeline.svg)

This is a different kind of performance target. In a backend you care about p50 and p99 latency, and a slow request annoys one user. In a game,
every frame is a request with a hard deadline, and there are 3,600 of them a minute. A p99 of 40 ms means a visible hitch about 36 times a minute.

Two habits follow:

- **Spread work out.** If building a piece of the world takes 50 ms, do it on another thread or do a slice each frame.
- **Avoid garbage.** Creating thousands of short-lived objects per frame makes the garbage collector run at a moment you didn't choose.

## Delta time

Suppose you write this:

```ts
player.x += 0.1; // every frame
```

On a 144 Hz screen the player now runs 2.4 times faster than on a 60 Hz screen. The fix is **delta time** (`dt`): the seconds since the last frame.
Speeds are stated per second and multiplied by it.

```ts
player.x += speed * dt; // speed in blocks per second
```

This is a **variable timestep**: each update covers however long the last frame took. It's simple, and fine for animation and cameras. It's weaker for
physics, for two reasons. Results vary slightly with frame rate, so a jump may reach a ledge on one computer and miss it on another. And one long frame becomes
one enormous step, which can carry a falling player straight through the floor.

## The fixed timestep

The usual answer is to run the simulation in equal steps, for example 1/60 of a second, whatever the screen is doing. Real time goes into an
**accumulator**, and you take out whole steps.

![Uneven frames feeding even simulation steps](img/fixed-timestep.svg)

```ts
const STEP = 1 / 60; // seconds of game time per simulation step

interface Game {
  update(dt: number): void;       // advance the simulation; keeps a copy of the previous state
  render(blend: number): void;    // draw, blending previous and current state
}

function startLoop(game: Game): void {
  let previous = performance.now();
  let accumulator = 0;

  function frame(now: number): void {
    // Cap long gaps (a hidden tab, a breakpoint) so we never try to catch up on minutes.
    accumulator += Math.min((now - previous) / 1000, 0.25);
    previous = now;

    while (accumulator >= STEP) {
      game.update(STEP);
      accumulator -= STEP;
    }
    game.render(accumulator / STEP); // 0 = previous state, 1 = current state
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
```

Two details matter. The cap prevents the "spiral of death", where a slow frame demands more steps, which makes the next frame slower still. The blend value
hides the mismatch between the two clocks: without it, a frame that got two steps and a frame that got none look like stutter.

Many small games skip this and use a variable timestep with `dt` capped. Speech Craft does: its `frame` function in [`packages/client/src/main.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/main.ts) never lets `dt` go above 0.05 seconds. That is a reasonable choice for a game where precise jumping isn't the point.

## State, update, render

Keep three things apart:

- **State** is plain data: positions, velocities, which block is where.
- **Update** changes state. It knows the rules and nothing about pixels.
- **Render** reads state and draws. It decides nothing.

You already believe this. It is `view = f(state)` from React, with a difference: there is no diffing step to save you. The scene is redrawn from scratch each frame, and
that is normal, because GPUs are built for it.

| You know | The game version |
|---|---|
| Event loop | Game loop, re-booked each frame |
| Reducer or service layer | `update(state, input, dt)` |
| React render | Render pass, every frame, with no diff |
| DB transaction | One simulation step: other code sees the world before it or after it, never halfway |
| Request timeout | Frame budget |
| Optimistic UI | Client prediction ([chapter 7](07-multiplayer.md)) |
| Event sourcing | World = seed + edits ([chapter 4](04-voxel-worlds.md)) |

## Determinism

A function is **deterministic** if the same inputs always give the same outputs. Web code often doesn't care. Games care a lot, because determinism buys you:

- **Small saves and small network messages.** Speech Craft never sends its landscape. The server sends a seed, one number, and the client generates the same hills
  using the same code in [`packages/shared/src/terrain.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/src/terrain.ts).
- **Reproducible bugs.** The same seed and inputs give the same failure.
- **Easy tests.** You can assert exact results.

The enemies are `Math.random()`, the current time, reading results in the order that threads happen to finish, and small floating-point differences. `Math.sin` isn't guaranteed to
match to the last digit across JavaScript engines, for example. Speech Craft's noise uses integer hashing and basic arithmetic, which are.

## Try it

1. Open `frame` in [`packages/client/src/main.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/main.ts). Label each line as input, update or render. Then change it to a fixed timestep. Can you feel the difference?
2. Throttle your CPU 6x in the browser's performance tools and walk around. What degrades first?
3. Find the determinism test in [`packages/shared/test/shared.test.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/test/shared.test.ts). Put a `Math.random()` into `generateChunk` and watch it fail. Then try a subtler break that it misses.

## Go deeper

- [Fix Your Timestep!](https://gafferongames.com/post/fix_your_timestep/), the standard article on this subject
- [Game Loop](https://gameprogrammingpatterns.com/game-loop.html), from the free book *Game Programming Patterns*
- [Anatomy of a video game](https://developer.mozilla.org/en-US/docs/Games/Anatomy), for the browser's version

[Contents](README.md) | Next: [The landscape](02-the-landscape.md)
