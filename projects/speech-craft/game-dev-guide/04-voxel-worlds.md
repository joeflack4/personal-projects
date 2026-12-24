# 4. Voxel worlds

**What you'll understand after this**

- How a block world is stored, and why it's cut into chunks
- Why you never draw blocks one at a time
- How face culling and greedy meshing work
- How a world of any size fits in a small save file

## Blocks are numbers in an array

A **voxel** is a cell in a 3D grid, as a pixel is a cell in a 2D one. Each cell holds a block id: 0 for air, 1 for grass, and so on. The definitions (name, colour, solid or not) live in a separate table, exactly like a foreign key to a lookup table.

One byte per block allows 256 types, and a flat `Uint8Array` is much smaller and faster than nested arrays or objects. A 3D position becomes one index:

```ts
// From packages/shared/src/terrain.ts: chunks are 16 wide, 16 deep and 64 high
export const chunkIndex = (lx: number, y: number, lz: number): number => (y * CHUNK_SIZE + lz) * CHUNK_SIZE + lx;
```

Ids are saved and sent over the network, so treat them like database keys. Append new ones; never renumber.

## Chunks

The world is split into **chunks**. In Speech Craft each is a 16 x 16 column, 64 blocks high: 16,384 blocks, or 16 KB. A chunk is the unit of almost everything: generating, meshing, drawing, culling and unloading. If you've used partitioned tables or paged
storage, it's the same idea with the same trade-off. Small chunks mean more overhead per block. Large ones mean that changing one block rebuilds more.

![Loaded, building and unloaded chunks around the player](img/chunk-grid.svg)

Finding a block takes two steps: which chunk (`Math.floor(x / 16)`), then where in it (`x` modulo 16). Beware of negative numbers. In JavaScript `-1 % 16` is `-1`, not 15. That is why [`world.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/src/world.ts) has its own small `mod` function, and forgetting it gives
you a world that breaks only west of the starting point.

## Never draw cubes one by one

The obvious approach is one cube mesh per block. Consider the numbers. Suppose you can see 200 chunks, each with about 6,000 solid blocks. That is 1.2 million cubes, 1.2 million draw calls and 14 million triangles. It won't run.

Almost all of those faces touch another block, so nobody can ever see them. Instead, build **one mesh per chunk** containing only the faces that could be seen.

![Naive, culled and greedy meshes of the same slab](img/meshing-comparison.svg)

### Step 1: cull hidden faces

For each solid block, look at its six neighbours. Emit a face only if the neighbour doesn't hide it.

```ts
type GetBlock = (x: number, y: number, z: number) => number;

// For each side: the direction it faces, and its 4 corners, counter-clockwise from outside.
const SIDES = [
  { n: [1, 0, 0],  c: [[1, 0, 1], [1, 0, 0], [1, 1, 0], [1, 1, 1]] },
  { n: [-1, 0, 0], c: [[0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 0]] },
  { n: [0, 1, 0],  c: [[0, 1, 1], [1, 1, 1], [1, 1, 0], [0, 1, 0]] },
  { n: [0, -1, 0], c: [[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]] },
  { n: [0, 0, 1],  c: [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]] },
  { n: [0, 0, -1], c: [[1, 0, 0], [0, 0, 0], [0, 1, 0], [1, 1, 0]] },
];

function buildMesh(size: number, height: number, get: GetBlock, isOpaque: (id: number) => boolean) {
  const positions: number[] = [], normals: number[] = [], indices: number[] = [];
  for (let y = 0; y < height; y++)
    for (let z = 0; z < size; z++)
      for (let x = 0; x < size; x++) {
        if (!isOpaque(get(x, y, z))) continue;
        for (const { n, c } of SIDES) {
          if (isOpaque(get(x + n[0], y + n[1], z + n[2]))) continue; // hidden face
          const first = positions.length / 3;
          for (const [cx, cy, cz] of c) { positions.push(x + cx, y + cy, z + cz); normals.push(...n); }
          indices.push(first, first + 1, first + 2, first, first + 2, first + 3);
        }
      }
  return { positions, normals, indices };
}
```

This one test usually removes well over 90% of the faces in solid ground. Two things to notice:

- **`get` must see into neighbouring chunks.** Otherwise you draw walls of useless faces at every chunk border.
- **The test is "opaque", not "solid".** You can stand on glass, but it doesn't hide the block behind it. Speech Craft has both `isSolid` and `isOpaque` in [`blocks.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/src/blocks.ts) for this reason.

The real mesher, `meshChunk` in [`packages/client/src/mesher.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/mesher.ts), has the same core. It adds texture coordinates, corner shading, and separate output for water and glass.

### Step 2: greedy meshing

A flat field still has 256 separate top faces per chunk, all the same. **Greedy meshing** merges neighbouring faces of the same type into larger rectangles. Work one layer and one direction at a time, treating it as a 2D grid:

```mermaid
flowchart TD
  A["Mark the visible faces of one layer in a 2D grid"] --> B{"Any face left?"}
  B -->|"no"| Z["Next layer or direction"]
  B -->|"yes"| C["Take the first one"]
  C --> D["Grow right while the type matches"]
  D --> E["Grow down while the whole row matches"]
  E --> F["Emit one rectangle and clear those cells"]
  F --> B
```

```ts
interface Rect { x: number; y: number; w: number; h: number; id: number }

// mask: one block id per cell, 0 = no visible face. It is cleared as we go.
function mergeFaces(mask: Uint8Array, width: number, height: number): Rect[] {
  const out: Rect[] = [];
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) {
      const id = mask[y * width + x];
      if (id === 0) continue;
      let w = 1;
      while (x + w < width && mask[y * width + x + w] === id) w++;
      let h = 1;
      const rowMatches = (row: number) => {
        for (let i = 0; i < w; i++) if (mask[row * width + x + i] !== id) return false;
        return true;
      };
      while (y + h < height && rowMatches(y + h)) h++;
      for (let j = 0; j < h; j++) mask.fill(0, (y + j) * width + x, (y + j) * width + x + w);
      out.push({ x, y, w, h, id });
    }
  return out;
}
```

"Greedy" means it takes the first rectangle that fits and never reconsiders. The result isn't always the minimum, but it's quick and close.

It has costs. A tile from a texture atlas can't simply repeat across a merged rectangle, and smooth corner shading only merges where the shading matches. Start with culling. Add greedy meshing when measurements say that triangles are your problem. Speech Craft has corner shading and only culls.

## Loading as you move

Each time the player enters a new chunk, the game decides which chunks should exist, sorts them by distance, and works through the list. The **render distance** is the radius, and cost grows with its square: going from 8 to 12 chunks more than doubles the work.

Generating and meshing are pure computation, so they fit well in a **Web Worker**, a background thread with its own memory. Send it the block data, get typed arrays back. Pass the arrays as *transferable* objects, which hands over the memory without copying it. 

Speech Craft does this in [`packages/client/src/mesh.worker.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/mesh.worker.ts), with a neat twist: it never sends block data. The worker keeps its own copy of the world, built from the same seed and the same edits. Determinism pays again.

When a block changes, rebuild its chunk. If it sits on a border, rebuild the neighbour too, because a face there may have appeared or disappeared. `Chunks.apply` marks these as dirty, so a batch of edits rebuilds each chunk once, however many blocks it holds. (Big builds are deliberately applied in about 12 batches, so you can watch them rise.)

## Seed + edits

Terrain is deterministic, so untouched chunks never need saving. Speech Craft's `World` class holds two things: a seed, and a map of the blocks people have changed. To load a chunk it generates the original, then applies the edits on top.

```mermaid
flowchart LR
  S["Seed"] --> GEN["generateChunk"]
  GEN --> C["Original chunk"]
  E["Edit map for this chunk"] --> M["Apply edits"]
  C --> M --> W["Chunk you see"]
  P["Player or helper"] -->|"new edit"| E
```

It's event sourcing with a computed starting snapshot. The save file is the size of what people built, not the size of the world. There is a catch: **changing the terrain code changes every existing world** under the players' buildings. Treat a generator change as a schema migration. Store a
generator version with the save, and keep the old code for old worlds.

## Level of detail

Distant terrain covers few pixels, so it can use coarser meshes: this is **level of detail** (LOD). In block worlds that could mean merging 2 x 2 x 2 blocks into one for far chunks. The seams between levels are fiddly. Fog and a sensible render distance postpone the need for a long
time.

## Try it

1. Work out how many bytes the edits of a 10 x 10 x 5 solid build take when sent as JSON `[x, y, z, id]` arrays. How would you shrink that?
2. In `meshChunk`, make `get` return air outside the chunk. Compare `speechcraft.stats().triangles` before and after, then fly underground and look at the borders.
3. [`packages/client/test/mesher.test.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/test/mesher.test.ts) checks that a lone block adds six faces. Extend the idea: a single block surrounded by air gives 6 faces, two touching blocks give 10, and a full 3 x 3 x 3 cube gives 54.
4. Change `CHUNK_SIZE` to 32 in a scratch branch. What gets better and what gets worse?

## Go deeper

- [Meshing in a Minecraft Game](https://0fps.net/2012/06/30/meshing-in-a-minecraft-game/), the classic article on culling and greedy meshing
- [Ambient occlusion for Minecraft-like worlds](https://0fps.net/2013/07/03/ambient-occlusion-for-minecraft-like-worlds/), for soft corner shading
- [Voxel geometry in the Three.js manual](https://threejs.org/manual/#en/voxel-geometry), a step-by-step version of this chapter
- [Using Web Workers](https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Using_web_workers)

Previous: [3D graphics](03-3d-graphics.md) | [Contents](README.md) | Next: [Procedural terrain](05-procedural-terrain.md)
