# 7. Multiplayer

**What you'll understand after this**

- Why games put one server in charge
- How movement looks smooth when updates arrive 10 or 20 times a second
- What prediction and reconciliation are, and when you can do without
- When WebSocket is enough
- What it costs to run

## The problem

Every player has a copy of the world. The copies must agree, messages take 20 to 200 ms to arrive, and some players will lie. You know this as a distributed system with untrusted clients and a very impatient user interface.

**Peer-to-peer** means players talk to each other directly. It saves server costs, but someone must still settle disagreements, home routers get in the way, and players can see each other's addresses. For children, that last point alone rules it out.

**Client and server** means everyone talks to one machine. If that machine's version of events is the truth, it is an **authoritative server**. Clients send requests ("I want to break this block"), not facts.

Speech Craft uses an authoritative server for the world. The message types are in [`packages/shared/src/protocol.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/shared/src/protocol.ts), shared by both sides, and `parseClientMessage` checks every message before the server uses it. It's the validation you would do at any API boundary.

## A block edit

```mermaid
sequenceDiagram
  participant A as Player A
  participant S as Server
  participant B as Player B
  A->>A: Show the change at once
  A->>S: edit x, y, z, block
  S->>S: Check the message, then change the world
  S->>A: edits
  S->>B: edits
  B->>B: Update the block, rebuild the chunk mesh
  Note over A,S: If the server refuses, it must send the true block so A can undo its guess
```

Speech Craft's server refuses an edit that is more than 10 blocks from the player, or that comes too fast. It then sends back the true block, which corrects the sender's copy.

Showing the change before the server confirms is **optimistic UI**. Applying the same edit twice does no harm, because "block at (3, 20, 7) is stone" is **idempotent**. That one property makes block worlds much easier to synchronise than most games.

If two players edit the same block at once, the server handles one message and then the other, and the last one wins. For blocks, that's good enough.

Joining is just as simple. The server sends the seed and the list of edits. The client generates the rest itself. Look at the `welcome` message.

## Movement is different

Blocks change now and then. Positions change constantly. Sending one per frame is wasteful, so clients and servers send at a fixed **tick rate**, commonly 10 to 60 times a second.

If you draw other players exactly where the last message put them, they jump ten times a second. **Snapshot interpolation** fixes this. Draw them slightly in the past, so there are always two known positions to blend between.

![Interpolating between two snapshots with a 100 ms delay](img/snapshot-interpolation.svg)

```ts
interface Snapshot { t: number; x: number; y: number; z: number }

class RemotePlayer {
  private buffer: Snapshot[] = [];

  push(s: Snapshot): void {
    this.buffer.push(s);
    if (this.buffer.length > 20) this.buffer.shift();
  }

  /** Position to draw at time `now` (ms), a little behind the newest data. */
  sample(now: number, delay = 100): Snapshot | null {
    const t = now - delay;
    const b = this.buffer;
    if (b.length === 0) return null;
    if (t <= b[0].t) return b[0];
    for (let i = 1; i < b.length; i++) {
      if (t <= b[i].t) {
        const [p, q] = [b[i - 1], b[i]];
        const k = (t - p.t) / (q.t - p.t);
        return { t, x: p.x + (q.x - p.x) * k, y: p.y + (q.y - p.y) * k, z: p.z + (q.z - p.z) * k };
      }
    }
    return b[b.length - 1]; // nothing newer has arrived: hold still
  }
}
```

The delay should be at least one send interval, and a bit more to cover uneven arrival. Angles need care: from 350 to 10 degrees is 20 degrees forward, not 340 back.

Many small games use something simpler: each frame, move the drawn player a fraction of the way to the newest position. It needs no buffer or clock, and it lags unevenly. For a building game, few people notice. Speech Craft sends positions 10 times a second and smooths them this way, in [`packages/client/src/remote.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/remote.ts).

## Prediction and reconciliation

If your own movement had to go to the server and back before you saw it, the controls would feel like mud. So the client moves you immediately. This is **client-side prediction**. The question is what happens when the server disagrees.

In a strict design, the client sends numbered *inputs*. The server runs the same movement code and replies "after input 57 you were here". The client goes back to that state and replays inputs 58 onwards. That is **server reconciliation**. If you've used Git, it's a rebase: take the upstream state, and re-apply your
local commits on top.

It needs shared, near-deterministic movement code, and careful bookkeeping. It's essential in a competitive shooter.

Speech Craft's protocol takes the lighter road. The client's `state` message carries a *position*, not inputs, so each client is the authority on where its own player is, while the server is the authority on blocks. The price is that a modified client could fly or teleport. In a cooperative building game with no score, that's a fair trade.
If it stops being fair, the first step is cheap: have the server reject impossible speeds.

## A helper build, reaching everyone

```mermaid
sequenceDiagram
  participant A as Player A
  participant S as Server
  participant H as Helper logic
  participant B as Player B
  A->>S: agent_request "build me a house here" plus what A is looking at
  S->>A: agent_event thinking
  S->>B: agent_event thinking
  S->>H: decide: text, history, nearby things
  H->>S: focus: the spot that is meant
  S->>A: agent_event focus, so the helper turns to look
  H->>S: build_structure, house, size 3, at the aimed spot
  S->>S: Validate, run the generator, apply edits, remember for undo
  S->>A: edits
  S->>B: edits
  S->>H: reply: what really happened
  H->>S: words and an emote
  S->>A: agent_event result with a reply and an emote
  S->>B: agent_event result with a reply and an emote
```

The helper has no private channel into the world. Its builds arrive as the same `edits` message as a player's click. Player B's client doesn't need to know that a helper exists for the blocks to be right.

If the helper refuses a request, only the person who asked is told. What they wrote reaches the other players only after it has passed the checks.

![Two players in one world, with a house and a waterfall the helper built](https://raw.githubusercontent.com/joeflack4/speech-craft/main/docs/screenshots/multiplayer-builds.jpg)

Other players are drawn as small round robots. The colour is computed from the player's id, so everyone sees the same colour without it ever being sent.

## WebSocket, WebRTC and the rest

A **WebSocket** runs over TCP. Messages arrive complete and in order. The weakness is **head-of-line blocking**: if one packet is lost, everything after it waits for the resend. On bad Wi-Fi this shows as a freeze followed by a rush.

Fast games use **UDP**, where a lost packet is simply lost. For positions that's ideal, since a newer one is on its way. Browsers don't allow raw UDP. The alternatives are **WebRTC data channels**, which can be set to unreliable but are awkward to run on a server, and **WebTransport**, which is newer and cleaner and less
widely supported.

WebSocket is right for a building game. Reconsider if you add racing or fighting.

## Rooms, saving and cheating

A **room** is one shared world with its players. One process can hold many small rooms. Beyond that you run several processes and need a lookup from room to process. A game room can't move between servers per request as an HTTP call can, because its state lives in memory. These are **stateful** servers, and it's the main
way that game hosting differs from what you're used to.

**Persistence** is simple here: write the seed and the edits to disk, on a timer and at shutdown. Write to a temporary file and rename it, so that a crash can't leave half a file. Speech Craft saves every 10 seconds if something changed, and holds one room of up to 16 players per server.

On **cheating**, the rule is short: the client is in the player's hands, so never trust it. Check ranges, check rates, and limit what one message can do. In a children's world, the more likely trouble is a visitor who destroys what others built or types rude things. Undo, backups and private rooms matter more than anti-cheat.

## What it costs

For a small game, computing power isn't the limit. A position update is about 100 bytes. With 10 players at 10 updates a second, the server receives 100 messages a second and sends about 900. That's around 90 KB a second. But outgoing traffic grows with the *square* of the players in a room, so rooms stay small, or players only
hear about those nearby (**interest management**).

Two things surprise people. Open sockets keep a serverless instance running, so "scale to zero" stops saving money while anyone is connected. And helper requests cost real money each, so limit them per player and per day. Speech Craft does both.

## Try it

1. Open the game in two browser windows. Use the browser's network panel to read the WebSocket messages while you walk and build.
2. In the server, delay every outgoing message by 200 ms. What still feels fine, and what doesn't?
3. Add a speed check for `state` messages: ignore any that move a player more than 30 blocks in a second. What must you allow for? (Hint: the helper can teleport people.)
4. Replace the smoothing in [`remote.ts`](https://github.com/joeflack4/speech-craft/blob/main/packages/client/src/remote.ts) with the snapshot buffer above. The protocol has no timestamps, so use the arrival time. What goes wrong on a bad connection?
5. Work out the size of the `welcome` message for a world with 50,000 edits. When does it need to be split up?

## Go deeper

- Gabriel Gambetta's series: [architecture](https://www.gabrielgambetta.com/client-server-game-architecture.html), [prediction](https://www.gabrielgambetta.com/client-side-prediction-server-reconciliation.html), [interpolation](https://www.gabrielgambetta.com/entity-interpolation.html). The best place to start.
- [Snapshot Interpolation](https://gafferongames.com/post/snapshot_interpolation/) by Glenn Fiedler
- [Source Multiplayer Networking](https://developer.valvesoftware.com/wiki/Source_Multiplayer_Networking), how Valve's shooters do it
- MDN on [WebSockets](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API), [WebRTC](https://developer.mozilla.org/en-US/docs/Web/API/WebRTC_API) and [WebTransport](https://developer.mozilla.org/en-US/docs/Web/API/WebTransport_API)

Previous: [Player, physics and feel](06-player-physics-and-feel.md) | [Contents](README.md) | Next: [The talking helper](08-the-talking-helper.md)
