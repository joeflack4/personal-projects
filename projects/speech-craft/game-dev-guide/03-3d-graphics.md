# 3. 3D graphics in one chapter

**What you'll understand after this**

- How a list of numbers becomes a picture
- What meshes, normals, UVs, materials and the camera do
- What a draw call is, and why you want fewer of them
- Why water is harder than stone

## Coordinates

A position is three numbers. Three.js uses a right-handed system with **Y up**, so the ground is the X-Z plane. A camera with no rotation looks along negative Z. Other tools
disagree: Unreal and Blender have Z up. Swapped or mirrored axes are the most common beginner bug, so check them first when something looks wrong.

![World axes and the camera's view frustum](img/axes-and-frustum.svg)

In Speech Craft one unit is one block. `forwardFromYaw` in [`packages/shared/src/types.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/src/types.ts) states the convention in one line: yaw 0 looks toward -Z, called north, and positive yaw turns left.

## Triangles

GPUs draw triangles. A **vertex** is a corner point. Three make a triangle, and a **mesh** is a list of them. A cube is 6 faces, each made of 2 triangles, so 12 triangles.

![A block's faces, triangles, normal and texture coordinates](img/cube-anatomy.svg)

Each vertex can carry more than a position:

- **Normal:** the direction the surface faces. Lighting needs it. Two faces that share an edge have different normals, so a cube needs 24 vertices, not 8.
- **UV:** where on a 2D image this vertex samples its colour. U goes across, V goes up.
- **Colour:** a tint, blended across the triangle.

An **index** list says which vertices form each triangle, so shared ones aren't repeated. The order matters: seen from outside, corners run counter-clockwise. The GPU skips triangles that run the other way, because
they face away from you. This is **back-face culling**. If your cubes look inside-out, the order is reversed.

A **texture atlas** packs many tiles into one image, so one material can cover every block type. Speech Craft has no image files at all: [`packages/client/src/textures.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/textures.ts) paints a 16 x 16
pixel tile for each block when the game starts, using the colours in [`packages/shared/src/blocks.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/src/blocks.ts).

## The camera

A camera is a position, a direction, and a shape of view:

- **Field of view (FOV):** the vertical angle you can see. 60 to 75 degrees is typical. Wide feels fast and distorts the edges; narrow feels zoomed in.
- **Near and far planes:** nothing closer or farther is drawn.
- **Frustum:** the cut-off pyramid between them.

The maths is two 4x4 matrices. The **view matrix** moves the world so the camera sits at the origin. The **projection matrix** squashes the frustum so distant things get smaller. You rarely write them by hand: Three.js
computes both from `camera.position`, its rotation and its FOV.

## The pipeline

```mermaid
flowchart LR
  CPU["CPU: choose what to draw"] -->|"draw call"| VS["Vertex shader: where is each corner on screen?"]
  VS --> R["Rasteriser: which pixels does the triangle cover?"]
  R --> FS["Fragment shader: what colour is each pixel?"]
  FS --> D["Depth test: is something nearer already there?"]
  D --> FB["Frame on screen"]
```

A **shader** is a small program that runs on the GPU, thousands of copies at once. The vertex shader runs once per vertex, the fragment shader about once per covered pixel. The nearest thing you know is `map()` with no shared state: each copy
sees only its own input, which is why the work can be spread over thousands of cores.

A **material** is a shader plus its settings. `MeshLambertMaterial` is cheap matte lighting. `MeshStandardMaterial` is physically based, prettier and costlier. You can go a long way before writing a shader yourself.

## Draw calls

A **draw call** is the CPU telling the GPU "draw this mesh with this material". Each has a fixed overhead, mostly on the CPU. The analogy is a database: 10,000 tiny queries are slower than one query returning 10,000 rows. It's the N+1 problem.

As a rough guide, a browser game is comfortable with a few hundred draw calls and in trouble with many thousands. So you **batch**: merge a whole chunk of blocks into one mesh. When you need many copies of one shape, such as trees, use **instancing**: one
call, one mesh, a list of positions.

## Depth, and why water is hard

Triangles arrive in any order. To make near things cover far ones, the GPU keeps a **depth buffer** with the distance of the nearest thing drawn so far at each pixel. A new pixel that is farther away is thrown out.

This works perfectly for solid things. It fails for see-through ones. To blend blue water over sand, the sand must be drawn already. If the water goes first, it writes its depth, and the sand behind it is thrown out.

The usual recipe:

1. Draw all opaque things, in any order (near to far is fastest).
2. Draw transparent things from far to near, testing depth but not writing it.

Sorting happens per object, not per triangle, so two pieces of water in one mesh can still blend in the wrong order. Block games usually put water in a second mesh per chunk, sort the chunks, and accept small errors. Speech Craft builds up to five
meshes per chunk (solid, cutout, water, glass and glow), and its water material has `depthWrite: false`. See [`packages/client/src/chunks.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/chunks.ts).

**Z-fighting** is a related problem: two surfaces at almost the same depth flicker, because the depth buffer has limited precision. Pushing the near plane out from 0.01 to 0.1 helps more than anything you do to the far plane.

## Light and fog

A cheap outdoor setup has two parts: a **directional light** for the sun, where brightness depends on the angle between the normal and the light, and an **ambient** or **hemisphere** light so shaded sides aren't black. Three.js calls these `DirectionalLight` and
`HemisphereLight`.

Real shadows need **shadow mapping**: draw the scene once from the sun's point of view, then check whether each pixel was visible from there. That costs a second pass over the scene. Block games often fake it. Fixed brightness per face direction, plus darker corners
(**ambient occlusion**), does most of the work for almost nothing. Speech Craft does both, in [`packages/client/src/mesher.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/mesher.ts).

**Fog** blends distant pixels into the sky colour. It adds depth, and hides the edge where the world stops loading. Match the fog colour to the sky and end it just inside the loading distance, as [`packages/client/src/sky.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/sky.ts) does.

## Culling

The cheapest triangle is the one you don't send.

- **Frustum culling:** skip objects outside the view. Three.js does it per mesh, using a bounding sphere, which is one reason to split the world into chunks.
- **Back-face culling:** skip triangles facing away.
- **Occlusion culling:** skip things hidden behind others. Harder, and rarely needed at first.

## WebGL and WebGPU

**WebGL** is the older browser interface to the GPU. It works almost everywhere. **WebGPU** is its successor: less CPU overhead per draw call, and **compute shaders**, which run general work on the GPU. Browser support arrived more recently and varies by operating
system.

Three.js offers a WebGPU renderer that falls back to WebGL 2, so the choice isn't permanent. For a block world of modest size, WebGL is enough, and Speech Craft uses `WebGLRenderer`. Consider WebGPU when you want terrain or particles computed on the GPU.

## Try it

1. Set the camera's FOV to 30, then 110. Walk around with each.
2. Turn on wireframe for the terrain material (`material.wireframe = true`). Look for the triangles. How many cover a flat field?
3. Type `speechcraft.stats()` in the browser console to see draw calls and triangles. Turn to face the sky, then the ground, and compare.
4. Look at a lake through a glass block, from several angles. Can you find an angle where the order is wrong?

## Go deeper

- [WebGL2 Fundamentals](https://webgl2fundamentals.org/), to understand what Three.js hides
- [LearnOpenGL: coordinate systems](https://learnopengl.com/Getting-started/Coordinate-Systems), the clearest account of the matrices
- [The Book of Shaders](https://thebookofshaders.com/), a gentle start on fragment shaders
- [WebGPU Fundamentals](https://webgpufundamentals.org/) and the [Three.js WebGPURenderer page](https://threejs.org/docs/pages/WebGPURenderer.html)

Previous: [The landscape](02-the-landscape.md) | [Contents](README.md) | Next: [Voxel worlds](04-voxel-worlds.md)
