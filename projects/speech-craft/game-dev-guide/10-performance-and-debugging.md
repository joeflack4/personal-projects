# 10. Performance and debugging

**What you'll understand after this**

- What to measure, and in what order
- How to tell a CPU problem from a GPU problem
- What usually makes voxel games slow
- How to test a game automatically

## Measure frame time, not FPS

**Frames per second** (FPS) is a poor unit, because it isn't linear. From 60 to 50 FPS costs 3.3 ms. From 30 to 25 costs 6.7 ms. Use **frame time** in milliseconds, which adds up the way costs do.

And look at the shape, not the average.

![Three kinds of slow frames in a frame-time graph](img/frame-time-graph.svg)

Track three numbers from the start and show them in a corner behind a debug key: frame time (with the worst of the last second), draw calls, and triangles. Three.js gives you the last two in `renderer.info.render`. In Speech Craft, `speechcraft.stats()` in the browser console returns them all, and F4 shows how the helper decided on its last answer.

## Find the bottleneck first

The CPU and GPU work in parallel, and the slower one sets the pace. Making the faster one faster changes nothing.

```mermaid
flowchart TD
  A["Frames are slow"] --> B{"Shrink the window to a quarter. Faster?"}
  B -->|"yes"| C["GPU, pixel cost: resolution, transparency, heavy shaders"]
  B -->|"no"| D{"Hide the terrain. Faster?"}
  D -->|"yes"| E["Too many triangles or draw calls"]
  D -->|"no"| F{"Look at the profiler: what fills the frame?"}
  F -->|"your code"| G["Game logic, meshing, or allocation"]
  F -->|"garbage collection"| H["Too many short-lived objects"]
  F -->|"layout or paint"| I["HUD updates every frame"]
```

The shrinking test works because the number of pixels falls while everything else stays the same.

**Tools:**

- **Chrome's Performance panel.** Record five seconds of walking. Look for long tasks and saw-tooth memory. Use CPU throttling to imitate a school laptop.
- **[Spector.js](https://spector.babylonjs.com/)** captures one frame and lists every draw call, with its textures and shaders. It answers "why is this invisible?"
- **[stats.js](https://github.com/mrdoob/stats.js)** is a tiny frame-time graph for the corner of the screen.
- **`performance.mark` and `performance.measure`** add your own named blocks, such as "mesh chunk", to the recording.

## What usually makes voxel games slow

| Symptom | Likely cause | Usual fix |
|---|---|---|
| Hitch when walking into new land | Generating or meshing on the main thread | A worker, or a limit per frame |
| Hitch at regular intervals | Garbage collection | Reuse arrays and vectors; use typed arrays |
| Slow everywhere, CPU busy | Too many draw calls | One mesh per chunk, fewer materials |
| Slow when facing water or leaves | Overlapping see-through surfaces | Opaque leaves, one water layer |
| Slow on high-resolution screens | Too many pixels | Limit the pixel ratio: `Math.min(devicePixelRatio, 2)` |
| Memory grows as you explore | GPU buffers never freed | Call `geometry.dispose()` when unloading |
| Hitch after a helper build | Remeshing one chunk once per block | Apply all edits, then rebuild each chunk once |

The memory one surprises web developers. JavaScript's collector doesn't know about buffers on the GPU. Removing a mesh from the scene doesn't free them. You must call `dispose()`, as you would close a file.

On **garbage**: `new Vector3()` in a function called 10,000 times a frame is a problem. In a function called once a frame it isn't. Fix what the profiler shows, and leave the rest readable.

## Bugs you'll meet

- **Nothing on screen.** The camera is inside something, the object is behind it, the scale is wrong, or there is no light. Try a bright `MeshBasicMaterial`, which ignores light.
- **`NaN` spreads.** One division by zero makes a position `NaN`, then the camera, then the whole screen goes blank. Check with `Number.isFinite` where values enter.
- **Works at spawn, breaks elsewhere.** Negative coordinates. See the `mod` function in chapter 4.
- **Works alone, breaks with two players.** Something relied on the order of messages.
- **Flickering surfaces.** Z-fighting. See chapter 3.

Debug by drawing. Show the player's collision box, chunk borders, the ray, and the block the helper thinks you mean. Ten minutes spent on a debug overlay saves hours of reading logs.

## Testing

"You can't unit test a game" is half true. You can't test whether it's fun. You can test nearly everything under it, if the rules are separate from the drawing.

```mermaid
flowchart BT
  U["Many: pure functions. Noise, meshing, collision, raycast, generators, catalogue checks"]
  I["Some: a real server with two test clients. Join, edit, see the edit"]
  S["Few: a headless browser. Loads, no errors, screenshot looks right"]
  P["Regular: people playing. Is it clear? Is it fun?"]
  U --> I --> S --> P
```

- **Pure functions.** [`packages/shared`](https://github.com/joeflack4/speech-craft/tree/main/packages/shared) has no rendering and no network, so its tests are as easy as backend tests. Speech Craft uses Vitest.
- **Properties, not only examples.** For every structure, size and direction: under the block limit, inside the height range, never replaces the player. A loop covers hundreds of cases, and a new structure is tested the moment it joins the list.
- **Fixed seeds.** Keep a hash of one generated chunk. If it changes, you've altered existing worlds, and the test tells you before the players do.
- **The helper.** In tests, replace the models with fake ones that give fixed answers, so the pipeline around them can be tested exactly. Separately, keep a file of sentences with the expected action, and score each decider on it. A language model won't give the same answer every time, so track a pass rate, not a single run.
- **Screenshots.** Playwright can open the game, wait for terrain and compare the picture with a saved one. Headless browsers may draw with software instead of a GPU, so allow a small difference and fix the seed, the time of day and the camera.

A useful trick is a test-only entry point that sets the position and time directly. Clicking through menus in tests is slow and fragile.

## Try it

1. Record five seconds of walking in the Performance panel. What is the longest task?
2. Add marks around chunk meshing and find its average and worst times.
3. Remove the `dispose()` calls in a scratch branch, walk for two minutes, and watch `renderer.info.memory`.
4. [`packages/shared/test/shared.test.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/test/shared.test.ts) builds every structure at sizes 1, 3 and 5 on flat ground. Add sizes 2 and 4, then uneven ground and water. What breaks?

## Go deeper

- [Chrome Performance panel](https://developer.chrome.com/docs/devtools/performance)
- [WebGL best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices)
- [Playwright visual comparisons](https://playwright.dev/docs/test-snapshots) and [Vitest](https://vitest.dev/)

Previous: [UI, audio and art](09-ui-audio-and-art.md) | [Contents](README.md) | Next: [Shipping](11-shipping.md)
