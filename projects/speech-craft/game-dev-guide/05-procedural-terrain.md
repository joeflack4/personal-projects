# 5. Procedural terrain

**What you'll understand after this**

- What noise is, and why it isn't the same as randomness
- How adding layers of noise makes believable hills
- How biomes and trees are placed without breaking chunk borders
- Why "a house" is a function, and why the helper depends on that

**Procedural generation** means content made by code instead of by hand. The aim is a function from a position to a block, giving the same answer every time, for any position, in any order.

## Noise

If every column's height were `Math.random()`, you'd get static: spikes with no relation to their neighbours. Real hills are smooth, so nearby points should have similar heights. **Noise** is a function that looks random from afar and changes
smoothly up close.

The simplest kind is **value noise**:

1. Put a grid over the world. Give each grid point a repeatable random value, by hashing its coordinates with the seed.
2. For a position between grid points, blend the values of the corners around it.
3. Use a smooth curve for the blend, so you can't see the grid lines.

**Perlin noise** puts a random slope at each grid point instead of a random value, which looks less blocky. **Simplex noise** does something similar on a grid of triangles, and scales better to higher dimensions. All are used the same way.

Speech Craft uses value noise, in 37 lines with no dependencies: see `hash` and `noise2` in [`packages/shared/src/noise.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/src/noise.ts). The hash uses only integer operations, so every computer gets the same world.

## Octaves

One layer of noise gives smooth bumps of one size. Land has detail at every size: mountains, hills, dips, rubble. So you add several layers, called **octaves**. Each has twice the **frequency** of the last (smaller bumps) and half the **amplitude** (lower bumps). The result is
**fractal Brownian motion**, or fBm.

![Three octaves of noise adding up to a terrain profile](img/noise-octaves.svg)

```ts
type Noise2 = (seed: number, x: number, z: number) => number; // smooth, in 0..1

function fbm(noise: Noise2, seed: number, x: number, z: number, octaves = 4): number {
  let sum = 0, amplitude = 1, frequency = 1, total = 0;
  for (let i = 0; i < octaves; i++) {
    // A different seed per octave, so the layers don't line up.
    sum += noise(seed + i * 101, x * frequency, z * frequency) * amplitude;
    total += amplitude;
    amplitude *= 0.5;  // called "gain" or "persistence"
    frequency *= 2;    // called "lacunarity"
  }
  return sum / total;  // back to 0..1
}
```

If you've worked with signals, this is building a spectrum: strong low frequencies and weak high ones. The knobs are worth learning by hand, because the right values are a matter of taste.

## Heightmap or density

There are two ways to turn noise into blocks.

A **heightmap** gives one height per column. Everything below is ground, everything above is air. It's fast and simple, and can't make caves or overhangs, because a column has only one surface.

A **3D density** function gives a number for every block: solid if positive, air if negative. It can make caves, arches and floating islands. It costs a noise lookup per block instead of per column, and it's harder to control. A common compromise is a heightmap
for the land with 3D noise used only to carve caves.

Speech Craft uses a heightmap. `heightAt` mixes one broad fBm layer with a second one that adds hills only where it passes a threshold, then clamps the result. Columns below sea level fill with water, and that's how lakes appear.

```mermaid
flowchart TD
  P["Seed, x, z"] --> H["heightAt: how high is the ground?"]
  P --> B["biomeAt: what kind of land?"]
  H --> COL["Fill the column: stone, dirt, top block"]
  B --> COL
  H --> W["Below sea level? Fill with water"]
  COL --> F["Scatter flowers"]
  W --> F
  F --> T["Add trees, including those rooted next door"]
  T --> OUT["Finished chunk, 16,384 bytes"]
```

## Biomes

A **biome** is a region with its own look: desert, forest, snow. The usual method is to sample one or two very slow noise functions, call them temperature and moisture, and look the pair up in a table. Speech Craft's `biomeAt` uses one for temperature and
another to choose between forest and meadow.

Hard switches at a biome border are fine for surface blocks and ugly for heights, because you get cliffs along the line. If biomes affect height, blend the heights near the border.

## Placing things

Scattering trees has two traps.

**Clumping.** A random chance per block gives some trees that touch and some large gaps. A neat fix is to divide the land into cells and put at most one tree at a random spot in each. Speech Craft does this with 7-block cells, and the biome sets the chance that a
cell has a tree.

**Chunk borders.** A tree rooted at the edge of one chunk has leaves in the next. If each chunk places only its own trees, you get trees sliced in half. If generating a chunk writes into its neighbour, the result depends on loading order and determinism is gone. The
solution is for each chunk to ask "which trees could reach into me?", including those rooted outside it, and to keep only the blocks that fall inside. Look at the end of `generateChunk`.

This is worth remembering beyond trees: **pull, don't push**. Each piece computes everything it needs, and nobody writes into anyone else's piece. It's the same reason that pure functions are easy to run in parallel.

## A house is a function

The helper needs to build things on request. Asking a language model for a list of 400 blocks is slow and often gives you a house with no door. Instead, write a **structure generator**: ordinary code that takes a few parameters and returns a list of block edits.

![A house generator turning parameters into layers of blocks](img/house-generator.svg)

(The figure is a sketch of the idea. The real house is a bit fancier.)

In Speech Craft each generator draws on a small `Canvas` using *local* coordinates: `u` is to the player's right, `v` is up, and `w` is away from the player. The canvas turns those into world positions, so one generator works in all four directions and the door always faces you.
It also finds the ground height, fills gaps under the floor and clears the space. Here is what a new one could look like:

```ts
// In the style of packages/shared/src/generators/structures.ts
const archway: Gen = (c) => {
  const p = palette(c.args.material, STONE);
  const half = pick(c.args.size, [1, 1, 2, 3, 4]);  // size 1..5 picks from the list
  const h = pick(c.args.size, [3, 4, 5, 6, 8]);
  c.prepare(half + 1, 0, h + 2);                    // level the ground, clear the air

  for (let v = 1; v <= h; v++) {
    c.set(-half - 1, v, 0, p.wall);
    c.set(half + 1, v, 0, p.wall);
  }
  for (let u = -half - 1; u <= half + 1; u++) c.set(u, h + 1, 0, p.trim);
  c.set(0, h, 0, B.lamp);
};
```

Notice what this buys:

- **Few parameters, sensible limits.** Size is 1 to 5, not "width in blocks". The worst request still gives a reasonable building.
- **It can be tested.** Assert that every house has a door at ground level and never exceeds a block count.
- **It returns data.** An edit list can be checked, counted, sent and undone. Nothing changes until someone applies it.
- **Variety is cheap.** Use a seeded hash for small choices such as window spacing, and no two need look alike, yet each can be reproduced.

You get polish by adding rules a builder would know. Corners use a different material. Roofs hang over the walls. Doors have a frame. Five such rules make a box look like a home.

## Try it

1. In `heightAt`, change the divisors 90 and 40 and the multiplier 28. Predict the result before you look. What would make islands?
2. Set the octave count to 1, then 8. Where do more octaves stop being visible?
3. Add `archway` as a structure: write the generator, register it next to the others, and add its id to `STRUCTURES` in [`catalogue.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/src/catalogue.ts). Then ask the helper for one.
4. Write a test that generates two neighbouring chunks in both orders and checks that you get the same bytes.

## Go deeper

- [Making maps with noise functions](https://www.redblobgames.com/maps/terrain-from-noise/), interactive and excellent; start here
- [Noise functions and map generation](https://www.redblobgames.com/articles/noise/introduction.html), for the signal-processing view
- [Fractal Brownian motion](https://thebookofshaders.com/13/) in The Book of Shaders
- [Improving Noise](https://mrl.cs.nyu.edu/~perlin/paper445.pdf), Ken Perlin's two-page paper

Previous: [Voxel worlds](04-voxel-worlds.md) | [Contents](README.md) | Next: [Player, physics and feel](06-player-physics-and-feel.md)
