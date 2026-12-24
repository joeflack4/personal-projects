# 9. UI, audio and art

**What you'll understand after this**

- How to put an interface over a 3D scene
- How to get a consistent look without being an artist
- Where to find sounds and music you may use
- What makes a game comfortable for children, and for people with disabilities

## The interface

The information drawn over the game is the **HUD** (heads-up display): crosshair, block bar, chat. In a browser, you can draw it inside the 3D scene or lay HTML over the canvas. Use HTML. You get text layout, focus, screen readers and CSS, all of which you already know, and you'd have to rebuild them in WebGL.

Three rules keep it healthy:

- **Update it only when something changes.** The scene redraws 60 times a second. The HUD shouldn't. Setting `textContent` every frame causes needless layout work.
- **Let clicks through.** Put `pointer-events: none` on the overlay, and turn it back on for actual controls.
- **Decide who has the keyboard.** When the chat box is open, W must type a letter, not walk. This is the most common bug in browser games.

```mermaid
stateDiagram-v2
  [*] --> Menu
  Menu --> Playing: click to capture the mouse
  Playing --> Chat: press the chat key
  Chat --> Playing: send or cancel
  Playing --> Talking: hold the talk key
  Talking --> Playing: release
  Playing --> Menu: Escape, or focus lost
```

Making the input mode an explicit state, instead of five booleans, prevents most of those bugs.

## Art without artists

A small game doesn't need detail. It needs **consistency**: a plain style applied everywhere looks deliberate, and mixed styles look like an accident.

- **Choose a palette first.** 16 to 32 colours for the whole game. Speech Craft's blocks have theirs in [`blocks.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/src/blocks.ts). Use strong colours for things you can act on and calmer ones for the ground.
- **Separate by brightness.** Take a screenshot and remove the colour. If you can't tell path from grass, change the brightness, not the hue.
- **Use flat colours with small variation.** Shift the brightness of each block a few percent by hashing its position, and the field stops looking like plastic. In Speech Craft's mesher this is the variable `jitter`.
- **Make textures with code.** 16 x 16 pixels of noise in two or three shades is a convincing stone. Turn off texture smoothing (`NearestFilter`) to keep the pixels crisp. All of Speech Craft's textures are made this way, so there is nothing to license.
- **Let light do the work.** Sky colour, fog and the angle of the sun change the mood more than any model does. Sunset is one colour gradient.

Moving things need more care than still ones. The usual trick is **easing**: start fast, end slow. A block that pops in with a slight overshoot feels alive, and it's one line of maths.

## Sound

Sound is half the feel and usually gets a tenth of the time. When this was written, Speech Craft had no sound effects at all, only the helper's voice. Start with six effects: place, break, step, jump, a chime when the helper starts listening, and one when it finishes.

The browser's **Web Audio** API is a graph: sources connect to effects, then to the speakers. It'll feel like a pipeline of streams. Things to know:

- Browsers block sound until the player clicks. Create or resume the audio context on that first click.
- Vary the pitch of repeated sounds by about 5%, or footsteps become a machine gun.
- `PannerNode` places a sound in 3D, so you can hear the waterfall on your left.
- Lower the music while someone is talking to the helper. This is **ducking**, and it also helps recognition.
- Give music, effects and voice separate volume controls.

Short effects can be made in code with an oscillator and a volume curve, so there are no files or licences to track.

## Licences for assets

"Free" isn't a licence. Check each file:

- **CC0:** do as you like, no credit needed. The easiest.
- **CC BY:** credit the author.
- **CC BY-SA:** credit, and share changes to that asset under the same terms.
- **CC BY-NC:** no commercial use. Avoid it, since you may want to sell the game one day.

Good sources are [Kenney](https://kenney.nl/assets) (CC0 art and sound in matching styles), [OpenGameArt](https://opengameart.org/) and [Freesound](https://freesound.org/) (mixed licences, so filter). Keep a `CREDITS` file from day one with name, source and licence. Rebuilding that list later is miserable.

Don't copy Minecraft's textures, sounds or name. Rules and genres can be shared; assets and brands can't.

## Comfort and access

Useful to everyone, essential to some:

- Remappable keys, and a mouse sensitivity setting
- Everything said aloud also shown as text
- Everything possible by voice also possible by typing
- Never colour alone: add a shape or a label
- Options to turn off camera bob, shake and flashes
- Text of a readable size

For younger children, add:

- Few words, large targets, an icon beside every label
- No way to fail badly. Undo is a feature for children before it's a convenience.
- Forgiving language understanding: "make it more bigger" should work
- No pressure to return daily, no surprise purchases, and an obvious way to stop

## Try it

1. Take a screenshot of the game and convert it to greyscale. What is hard to tell apart?
2. Add one sound: a short tone when a block is placed, with random pitch within 5%.
3. Play for ten minutes using only the keyboard and chat, then only voice. Note every place where you got stuck.
4. Set `jitter` to 1 in [`mesher.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/mesher.ts) and look at a hillside. Then try twice the variation. Which level is right?

## Go deeper

- [Web Audio API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API)
- [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/), sorted by effort
- [WCAG 2.2 quick reference](https://www.w3.org/WAI/WCAG22/quickref/), for the menus
- [CC0](https://creativecommons.org/publicdomain/zero/1.0/), the text itself

Previous: [The talking helper](08-the-talking-helper.md) | [Contents](README.md) | Next: [Performance and debugging](10-performance-and-debugging.md)
