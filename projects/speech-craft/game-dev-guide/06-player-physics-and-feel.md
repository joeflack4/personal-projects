# 6. Player, physics and feel

**What you'll understand after this**

- How keys and mouse movement become motion
- Why the player isn't a normal physics object
- How to collide with a block world, one axis at a time
- How the game knows which block you're looking at
- What "game feel" is, and how to add some

## Input

Web input arrives as events. Games want to ask "is W held down right now?" So you turn events into state: a set of keys, added to on `keydown` and removed from on `keyup`. Each frame reads the set. Clear it when the window loses focus, or a player who alt-tabs while running will
keep running forever.

Use `event.code` (`KeyW`, the physical key) for movement, not `event.key`, so that WASD sits in the same place on a French keyboard.

For looking around, the mouse must be able to move forever without hitting the screen edge. The browser's **Pointer Lock** API hides the cursor and reports only movement. It needs a click to start, and Escape always ends it. Movement changes two angles: **yaw** (left and right) and **pitch**
(up and down). Clamp pitch to just under 90 degrees, or the view flips over.

Turn input into an **intent** first ("wants to go forward, wants to jump"), and let the movement code use only that. Then a gamepad, touch controls or a test script can supply the same thing.

## A kinematic controller

A full physics engine treats objects as rigid bodies: they have mass, they bounce, they topple. You don't want that for a player. Walking into a wall shouldn't spin you round.

So the player is usually **kinematic**: code decides its motion, and collision only stops it from going through things. The order for each step is:

1. Work out the wanted horizontal velocity from input and yaw.
2. Move the current velocity towards it (acceleration).
3. Add gravity: `vy -= gravity * dt`.
4. If a jump was pressed and the player is on the ground, set `vy` to the jump speed.
5. Move, resolving collisions.

Real gravity feels floaty in a game. Many games use two or three times 9.8; Speech Craft uses 28. To choose a jump speed, start from the height you want: `speed = Math.sqrt(2 * gravity * height)`. For a block world, aim for about 1.25 blocks, so that one block is easy and two are impossible.

```mermaid
stateDiagram-v2
  [*] --> Grounded
  Grounded --> Rising: jump
  Grounded --> Falling: walk off an edge
  Rising --> Falling: speed drops below zero
  Falling --> Grounded: land
  Falling --> Swimming: enter water
  Grounded --> Swimming: enter water
  Swimming --> Grounded: climb out
  Grounded --> Flying: toggle fly
  Falling --> Flying: toggle fly
  Flying --> Falling: toggle fly
```

## Colliding with blocks

The player is an **axis-aligned bounding box** (AABB): a box that never rotates. About 0.6 wide and 1.8 tall fits through a door. Blocks are boxes too, and testing two such boxes for overlap takes six comparisons. Better still, there's no need to search for nearby walls. The grid tells you which cells the box touches.

The trick is to **move along one axis at a time** and fix that axis before going on to the next.

![Resolving a collision along X and then Y](img/aabb-sweep.svg)

```ts
type Vec3 = [number, number, number];
interface Body { pos: Vec3; vel: Vec3; half: number; height: number; onGround: boolean } // pos = centre of the feet

const SKIN = 1e-4; // so that touching a wall doesn't count as being inside it

function moveAxis(b: Body, axis: 0 | 1 | 2, delta: number, solid: (x: number, y: number, z: number) => boolean): void {
  if (delta === 0) return;
  b.pos[axis] += delta;
  const lo = [b.pos[0] - b.half, b.pos[1], b.pos[2] - b.half].map((v) => Math.floor(v + SKIN));
  const hi = [b.pos[0] + b.half, b.pos[1] + b.height, b.pos[2] + b.half].map((v) => Math.floor(v - SKIN));

  let hit = false;
  for (let x = lo[0]; x <= hi[0]; x++)
    for (let y = lo[1]; y <= hi[1]; y++)
      for (let z = lo[2]; z <= hi[2]; z++) if (solid(x, y, z)) hit = true;
  if (!hit) return;

  // Put the leading side exactly on the face of the block it ran into.
  const front = axis === 1 ? b.height : b.half; // distance from pos to the far side
  const back = axis === 1 ? 0 : b.half;         // distance from pos to the near side
  b.pos[axis] = delta > 0 ? hi[axis] - front : lo[axis] + 1 + back;
  if (axis === 1 && delta < 0) b.onGround = true;
  b.vel[axis] = 0;
}

function move(b: Body, dt: number, solid: (x: number, y: number, z: number) => boolean): void {
  b.onGround = false;
  for (const axis of [0, 1, 2] as const) moveAxis(b, axis, b.vel[axis] * dt, solid);
}
```

Sliding along walls comes free. If X is blocked, Z still moves. If you resolved all axes together, the player would stick to every wall. Speech Craft's version is `Player` in [`packages/client/src/player.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/player.ts).

The limit is speed. If one step moves more than a block, the box can jump clean past a thin floor. This is **tunnelling**. The fixes are a maximum fall speed, small steps, or splitting a long move into pieces. Speech Craft caps the fall speed at 50 and splits moves into pieces of at most 0.4 blocks.

A second subtlety: when a player, or the helper, places a block where someone stands, they end up inside it. Refuse the edit, or push the player up. Builds by the helper make this common, so Speech Craft's server moves a build away from the person asking and from earlier builds, and the client lifts anyone who still ends up inside.

## Which block am I looking at?

To break a block you need the first one along the line of sight. The naive way is to step along the ray in small amounts and check each point. Steps that are too big skip corners; steps that are too small waste time.

The right tool is a **voxel DDA** (digital differential analyser). It jumps from grid line to grid line, visiting every cell the ray crosses exactly once.

![A ray stepping through a grid cell by cell](img/dda-raycast.svg)

```ts
function raycastBlocks(from: Vec3, dir: Vec3, max: number, solid: (x: number, y: number, z: number) => boolean) {
  const cell = from.map(Math.floor);                                   // the cell we are in
  const step = dir.map(Math.sign);                                     // which way each axis goes
  const perCell = dir.map((d) => (d === 0 ? Infinity : Math.abs(1 / d))); // ray length to cross one cell
  const next = dir.map((d, i) =>                                       // ray length to the next grid line
    d === 0 ? Infinity : (d > 0 ? cell[i] + 1 - from[i] : from[i] - cell[i]) / Math.abs(d));

  let before = [...cell];
  for (let t = 0; t <= max; ) {
    if (solid(cell[0], cell[1], cell[2])) return { block: cell, placeAt: before };
    const axis = next.indexOf(Math.min(...next));                      // the nearest grid line
    before = [...cell];
    t = next[axis];
    cell[axis] += step[axis];
    next[axis] += perCell[axis];
  }
  return null;
}
```

`dir` must have length 1 for `max` to mean blocks. The result includes the cell just *before* the hit, which is where a new block goes. Speech Craft's version is `raycast` in [`packages/shared/src/world.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/src/world.ts), and it does a second job: it tells the helper what "here" and "this" mean
([chapter 8](08-the-talking-helper.md)).

## Game feel

**Game feel** is how responsive and satisfying the controls are, separate from the rules. Two games with the same rules can feel dead and alive. You know a small version of this from interfaces: a button that reacts to being pressed feels better, though it does nothing more.

Techniques, roughly in order of value. Speech Craft has some of these and not others, which leaves you something to add.

- **Quick acceleration, quicker stopping.** Reaching full speed in about 0.1 seconds feels immediate and still smooth. Instant feels robotic; slow feels like ice.
- **Helping hands.** Speech Craft jumps up single blocks by itself when you walk into them, which suits younger players.
- **Coyote time.** Allow a jump for about 0.1 seconds after walking off an edge. Players believe they pressed in time.
- **Jump buffering.** Remember a jump pressed just before landing, and do it on touchdown.
- **Immediate feedback.** Breaking a block should give a sound, a few particles and the missing block within one frame. Don't wait for the server.
- **Small camera motion.** A slight bob while walking, a small dip on landing, a wider FOV when running. Keep it subtle, and let people turn it off, because it makes some people sick.
- **Show the target.** Outline the block under the crosshair, so nobody wonders what a click will do.

These are tuning problems with no correct answer. Put the constants in one place, change them while playing, and have someone else try it without explanation.

## Try it

1. In [`player.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/player.ts), gravity is 28 and the jump speed is 8.8. How high is that jump? Double gravity and change the jump speed so the height stays the same. Which feels better?
2. Walking speed changes instantly. Add acceleration, then coyote time: store the time you were last on the ground, and allow a jump within 100 ms of it.
3. Read [`packages/client/test/player.test.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/test/player.test.ts), then add a case: a player running diagonally into a wall keeps sliding along it.
4. Widen the FOV by 8 degrees while running, eased over 0.2 seconds. Play for five minutes, remove it, and see whether you miss it.

## Go deeper

- [Juice it or lose it](https://www.youtube.com/watch?v=Fy0aCDmgnxg), a 15-minute talk that makes a dull game lively, one trick at a time
- [The art of screenshake](https://www.youtube.com/watch?v=AJdEqssNZ-U), the same idea for action games
- [Pointer Lock API](https://developer.mozilla.org/en-US/docs/Web/API/Pointer_Lock_API)
- [fast-voxel-raycast](https://github.com/fenomas/fast-voxel-raycast), a small, readable implementation

Previous: [Procedural terrain](05-procedural-terrain.md) | [Contents](README.md) | Next: [Multiplayer](07-multiplayer.md)
