# User → agent → app effects: is there a library for this, or do I write one?

Written 2026-12-24. Sources were opened on that day unless marked "snippet only".

## Summary

1. **Recommendation: write a small standalone library for the part nobody covers (typed action catalogue, referents, a pluggable chooser, undo, trace), and use existing protocols for the wire.** AG-UI for app ↔ agent, MCP-shaped tool schemas for anything offered to outside agents.
2. **Second best: adopt CopilotKit + AG-UI whole** for React apps and write nothing. It fits the chart app, but not a game loop, and has no slot for a decision model.
3. The wire format is a solved problem. AG-UI already carries frontend-defined tools, context, shared state, tool-call events and interrupts. Don't invent another.
4. What isn't solved: every framework assumes an LLM picks a tool and writes free-form JSON arguments. None has a place for a typed-decision model, for "this/here", or for "the agent's change is the same action as a click".
5. MultiPaaS stays what it is (the run, approvals, cost, history, off-topic check). The new library sits in the app and gets a MultiPaaS adapter. It should not become part of MultiPaaS.

## The pattern

A person types or speaks. Something decides which of the app's own actions to run and with what parameters. The app validates and applies them through the same code path as a click. The agent says what happened.

```mermaid
sequenceDiagram
    participant U as User
    participant A as App (UI + state)
    participant E as Effects runtime
    participant D as Decider (rules / decision model / LLM)
    participant S as Agent service (policy, cost, history)

    U->>A: "move this tree over there" (text or speech)
    A->>E: utterance + context candidates (crosshair target, selection, pointed-at spot)
    E->>S: input guard: does this belong here? budget left?
    S-->>E: ok
    E->>D: which action? (choice over the catalogue)
    D-->>E: move_object, confidence 0.93
    E->>D: per-parameter questions (object = which candidate? destination = which candidate?)
    D-->>E: typed answers with probabilities
    E->>A: validated action(s)
    A->>A: apply through the normal reducer, push a history step
    A-->>E: result + new state description
    E->>S: record trace, cost
    E-->>U: reply ("Moved the oak to the hilltop. Say undo to put it back.")
```

```mermaid
flowchart LR
    subgraph App["App (browser, game client or app server)"]
        UI[Controls and chat or voice]
        REG[Action catalogue: typed specs + handlers]
        CTX[Context providers: selection, crosshair, viewport]
        HIST[State, history, undo]
        RT[Effects runtime: guard, segment, choose, fill, validate, execute, reply, trace]
    end
    subgraph Deciders["Deciders (pluggable, fall through)"]
        R[Rules]
        J[Decision model]
        L[LLM tool call]
    end
    subgraph Service["Agent service (one copy per app)"]
        POL[Tool modes, approvals, scope check]
        COST[Budget]
        RUNS[Run history, metrics, evals]
    end
    UI --> RT
    UI -- clicks send the same actions --> HIST
    REG --> RT
    CTX --> RT
    RT --> R --> J --> L
    RT -- AG-UI events or signed tool calls --> Service
    RT --> HIST
    REG -. optional: publish as MCP or WebMCP tools .-> EXT[Outside agents]
```

## What I already have

### VizPilot (chart app)

| Concern | How it's handled |
|---|---|
| Action catalogue | One discriminated union, `VizAction`, in a headless library with no DOM. A JSON Schema of it is generated for tools, and `parseActions` checks untrusted input |
| How the model picks | An LLM tool loop in the agent service. Six tools: four read-only (look at chart, chart guide, suggest charts, column values), and two that change (`change_chart` with 1 to 20 actions, `go_to_step`). So the model's real choice is inside the `actions` array, not between tools |
| Validation | `applyAction` throws an error whose message names the valid choices. It goes back to the model, or to the person |
| History and undo | Every change is a saved step (state, summary, who, actions). Undo and redo move a head pointer. The agent's steps are tied to its chat message |
| Approval | None. Everything can be undone, so nothing asks |
| Guards | The service's off-topic check, with a fixed refusal sentence. Instructions say that column names and values are data, not instructions |
| Cost | A per-user chat rate limit in the app, and the service's daily dollar limit |
| Boundary | The browser never calls the agent service. The app server starts a run; the service calls the app's tools back with a signed, short-lived pass that carries the user |
| Without a model | A rules provider ("group by X", "top 10", "make it a pie", "undo") using the same tools. It is also the fallback when the service fails |

The good idea here is the first row plus the last: one action vocabulary for clicks, rules and the model, and state as the single source of truth.

### MultiPaaS (agent service)

| Concern | How it's handled |
|---|---|
| Action catalogue | An agents file for each app: instructions, and tools with JSON Schema parameters, `changes`, and `mode` (on / ask / off). Tool code lives in the app, in any language |
| How the model picks | An LLM loop (Pydantic AI underneath, own rules on top). A trial matched a hand-written loop on every case at similar cost |
| Validation | The service checks arguments itself (the loop library doesn't for schema-defined tools). The app validates again |
| History | The service keeps run history and steps. The app keeps the conversation and the business record |
| Approval | `ask` mode pauses the run, saves it, and resumes on a decision. An optional `evidence` call asks the app for facts first, and refuses without asking anyone if they don't hold. An optional `check` confirms the work was really done |
| Guards | A `scope` block: one short separate model call per message, run beside the first step, with a fixed refusal. Client rules can only make a tool stricter |
| Cost | Limits on spend and on model calls, plus a hard limit at the model provider |
| Boundary | Server to server only. Signed pass per tool call with user, company, run, tool, body hash and an idempotency key, so a change is never made twice |

It also has metrics, evaluations, a dashboard and a mock model. It deliberately does not use MCP: for one app and its own agent, the signed pass carries more.

**What neither has:** a reusable client-side piece. VizPilot's catalogue, rules provider and "describe the state as text" code are specific to charts. The next app would write them again.

## What exists

| Option | What it gives this flow | Client-run actions | Approval | Chooser | Licence | Fit |
|---|---|---|---|---|---|---|
| AG-UI protocol | Event stream between app and agent: frontend tools, context, state snapshots and deltas, interrupts | Yes | Yes (interrupt) | LLM, in the backend framework | MIT | **Use for the wire** |
| CopilotKit | React, Vue, Angular, React Native components and hooks on AG-UI: frontend tools, shared state, generative UI | Yes | Yes | LLM | MIT | Good for React apps |
| Vercel AI SDK | Model calls, typed tool parts, client-side tools, tool approval | Yes | Yes | LLM | not checked | Good plumbing, TypeScript only |
| assistant-ui | Chat UI components; toolkits with backend, frontend and human tools | Yes | Yes | LLM | not checked | UI layer only |
| MCP, MCP Apps | Tool schemas for outside agents; sandboxed UI inside chat hosts | No (server tools) | Host-side | The host's LLM | open spec | For exposing the app to others |
| WebMCP | A page registers its own JS functions as tools for browser agents | Yes | Browser-side | The browser's agent | draft | Watch; cheap to add later |
| OpenAI Agents SDK | Agents, handoffs, guardrails, sessions, tracing, human in the loop | Not described | Yes | LLM | not checked | Backend loop |
| Claude tool use / Agent SDK | Client tools the app runs, strict schemas, forced tool choice | Yes (by definition) | Do it yourself | LLM | API | Backend loop |
| Pydantic AI | Loop, deferred tools (approval, external execution), AG-UI support | Yes (deferred) | Yes | LLM | not checked | Already under MultiPaaS |
| LangGraph | Graph runtime, `interrupt()` and resume with checkpoints | Via interrupts | Yes | LLM or any node | not checked | Heavier than needed |
| Microsoft Agent Framework | Successor to Semantic Kernel and AutoGen: agents, workflows, middleware | Via AG-UI | Yes | LLM | not checked | .NET, Python, Go shops |
| NLWeb | Natural-language queries over a site's content | No | No | LLM | MIT | Not this problem |
| Google ADK, A2UI | ADK: agent framework with tool confirmation. A2UI: agent sends declarative UI from a registered catalogue | A2UI renders, doesn't act | ADK yes | LLM | Apache 2.0 | A2UI is the closest idea in spirit |
| Command palettes (kbar) | Action registry: id, name, keywords, perform; undo history | Yes | No | The human | MIT | The right shape, no agent |
| Apple App Intents | Typed intents, entities, entity queries, system-run disambiguation | Yes | Yes | The OS | proprietary | The best design reference |
| LiveKit Agents, Pipecat | Voice pipelines; tools run in the agent process, can call the client | Via RPC | No | LLM | not checked | Voice transport only |

**AG-UI.** An open, event-based protocol between an app and any agent backend. The frontend declares its tools per run (`name`, `description`, JSON Schema `parameters`), sends context and shared state, and receives tool-call, state and message events. Human-in-the-loop runs end with an interrupt and resume on the next run. First-party SDKs are TypeScript, Python and .NET; many agent frameworks have adapters, Pydantic AI among them. This is the wire format I would otherwise have invented. ([intro](https://docs.ag-ui.com/introduction), [tools](https://docs.ag-ui.com/concepts/tools), [repo](https://github.com/ag-ui-protocol/ag-ui))

**CopilotKit.** The project AG-UI grew out of. Chat components, frontend tools "that let the agent act inside your app", shared state, human-in-the-loop, generative UI (including A2UI and MCP Apps), and voice. It is the most complete ready-made answer for a React app with a chat panel. ([docs](https://docs.copilotkit.ai/), [repo](https://github.com/CopilotKit/CopilotKit))

**Vercel AI SDK.** Tools are typed end to end: a client-side tool is run in `onToolCall` and answered with `addToolOutput`; approval-gated tools pass through explicit states. Good plumbing if the app server is TypeScript. ([docs](https://ai-sdk.dev/docs/ai-sdk-ui/chatbot-tool-usage))

**assistant-ui.** Chat UI components. Tools are defined once in a toolkit and can be backend, frontend or "human"; it can sit on the AI SDK or LangGraph. ([docs](https://www.assistant-ui.com/docs/guides/tools))

**MCP, MCP Apps, WebMCP.** MCP offers tools to agents I don't control. MCP Apps lets a server return a sandboxed HTML UI inside a chat host, which can call the server's tools back. WebMCP is a draft where a web page registers plain JavaScript functions as tools for a browser's agent; its example calls the page's own functions so the visible UI stays in sync, which is exactly the "same action as a click" idea. Chrome has an early preview. None of these is the app's own agent; they are doors for other people's agents. ([MCP Apps](https://modelcontextprotocol.io/docs/extensions/apps), [WebMCP draft](https://github.com/webmachinelearning/webmcp), [Chrome preview](https://developer.chrome.com/blog/webmcp-epp))

**OpenAI Agents SDK, Claude tool use, Pydantic AI, LangGraph, Microsoft Agent Framework, Google ADK.** All are backend loops: an LLM picks a tool and writes its arguments. They differ in how a run pauses for a person (Pydantic AI's deferred tools, LangGraph's `interrupt()`, ADK's `require_confirmation`) and how a tool can be executed elsewhere. Any of them can sit behind AG-UI. MultiPaaS already made this choice. ([OpenAI](https://openai.github.io/openai-agents-python/), [Claude](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview), [Pydantic AI](https://pydantic.dev/docs/ai/tools-toolsets/deferred-tools/), [LangGraph](https://docs.langchain.com/oss/python/langgraph/interrupts), [Microsoft](https://learn.microsoft.com/en-us/agent-framework/overview/agent-framework-overview), [ADK](https://adk.dev/))

**NLWeb, A2UI.** NLWeb answers questions over a site's content and doesn't change anything. A2UI is closer in spirit than it looks: the agent may only place components the app registered, and the stream is data, never code. That is the same safety argument as a discrete action catalogue, applied to UI. ([NLWeb](https://github.com/nlweb-ai/NLWeb), [A2UI](https://a2ui.org/))

**Command palettes and App Intents.** kbar's action is `id, name, keywords, perform`, with undo history. Apple's App Intents is the fullest version of the idea: an intent with typed parameters, entities the app can enumerate and search, and a system that resolves, disambiguates and confirms before `perform()` runs. That is the design to copy: the app supplies candidates, the chooser picks among them. ([kbar](https://github.com/timc1/kbar), [App Intents](https://developer.apple.com/documentation/appintents))

**Voice frameworks.** LiveKit Agents and Pipecat handle speech in and out. Their tools run in the agent process; LiveKit can call methods on the frontend over RPC. They are a transport for the utterance, not a model for app actions. ([LiveKit](https://docs.livekit.io/agents/build/tools/), [Pipecat](https://docs.pipecat.ai/guides/learn/function-calling))

**Games.** Work on natural-language building in Minecraft uses three representations:

- **Block lists.** The model writes blocks at coordinates as JSON, followed by a repair pass. ([T2BM](https://arxiv.org/abs/2406.08751))
- **Commands or code.** The model writes `/fill` commands, schematic files, or scripts. More expressive, but it runs model-written code. Mindcraft keeps code writing off by default for that reason and otherwise uses a fixed command list with typed parameters. ([Mindcraft](https://github.com/mindcraft-bots/mindcraft), [Talking-to-Build](https://arxiv.org/pdf/2507.20300), [BuilderGPT](https://github.com/CyniaAI/BuilderGPT))
- **Parameterized generators.** A fixed set such as `build_house(style, size, material, at)`. Least expressive, safest, fastest, and the only one a decision model can drive.

For a children's game with a fast chooser, the third is the base. An LLM writing block lists is an optional, slower path for requests the generators can't express.

## Where a decision model fits

Jev (TypeSafe AI) takes a state and a set of typed questions, and returns typed answers with probabilities. Question types: **Choice** (one of up to 255 named options, with a description each), **Score** (a rubric), **Noul** (is this statement true, 0 to 1) and **Box** (locate something in an image). All questions in a request are answered in parallel and independently. The vendor's own figures are 70 to 500 ms per request and a very low token price; it is hosted and in early access. ([blog](https://typesafe.ai/blog/introducing-system-one-models-and-jev), [docs](https://docs.typesafe.ai/), [Choice](https://docs.typesafe.ai/primitives/choice.md), [patterns](https://docs.typesafe.ai/patterns.md))

That maps onto the flow directly:

| Step | Question |
|---|---|
| Does this belong here? | Noul |
| Which action? | Choice over the catalogue, with a companion Noul "does any action fit?" (the docs advise this over a "none" option) |
| Which tree is "this"? | Choice over the app's candidates |
| How big, how many? | Score, or a Choice over buckets |
| Risky enough to confirm? | The probability, against a threshold that is higher for riskier actions |

Two limits follow. It can't write text, so replies come from templates or an LLM. And it can't invent a parameter value: every parameter must be a choice, a score, a flag, or a reference to a candidate the app supplied. Free text ("name it Bob") needs extraction by rules or an LLM.

**No framework I looked at has a slot for this.** They all assume the chooser is an LLM emitting a tool call. The nearest things are embedding routers that pick a route before the LLM runs ([Semantic Router](https://thenewstack.io/semantic-router-and-its-role-in-designing-agentic-workflows/), snippet only) and a LangGraph node, which can be any function. TypeSafe links a Python wrapper that makes an LLM answer the same typed questions, which is the useful mirror image: one question interface, several models behind it.

## Gaps

1. **A typed-decision chooser.** Covered above.
2. **Referents.** "This", "here", "that tree". Frameworks pass context as text for an LLM to read. None has "the app offers candidates, the chooser picks one" as a parameter type. App Intents does, at the OS level.
3. **One vocabulary for clicks and agent.** Frontend tools are a second entry point beside the UI's handlers. Making them the same thing, with one history, is left to the app. WebMCP's examples point the same way but it's a draft.
4. **Undo as part of the contract.** Protocols sync state; they don't define a step, its summary, or its inverse.
5. **Fallthrough.** Rules, then a decision model, then an LLM, each used only when the one before isn't confident. Everything else is "call the LLM".
6. **A decision trace** per utterance (which decider, which probabilities, what was applied) that can be replayed as an eval.
7. **A copy of the agent service per app.** Not a gap in the others so much as a choice of mine; the library must work with a service that is server-to-server only.

## Recommendation and proposed library shape

**Path (d) with (b): a standalone library, thin, speaking AG-UI on the wire.** Not part of MultiPaaS, because half of it runs in the browser or game client, and MultiPaaS is deliberately a server-side policy engine. Give it a MultiPaaS adapter instead.

**Second best: (a) adopt CopilotKit + AG-UI** for React apps. Choose it if the next two apps are ordinary web apps with a chat panel and an LLM is fast and cheap enough.

Name ideas: `effects` (what the first cut is called), `intentkit`, `actuate`. The first cut, `@speech-craft/effects`, already has the right core. The interfaces:

```ts
type ParamSpec =
  | { kind: 'choice'; options: Record<string, string | null> }        // name -> description
  | { kind: 'score'; min: number; max: number; rubric: string }
  | { kind: 'flag'; statement: string }
  | { kind: 'ref'; entity: string; optional?: boolean };              // picks a Candidate

interface ActionSpec<P = Record<string, unknown>> {
  id: string; title: string; description: string; examples: string[];
  params: Record<string, ParamSpec>;
  risk?: 'none' | 'confirm';            // 'confirm' -> approval before execute
}

interface Candidate { id: string; entity: string; label: string; data?: unknown }   // "the oak under the crosshair"
interface AppContext { describe(): string; candidates(entity: string): Candidate[] }

interface Question { id: string; kind: ParamSpec['kind'] | 'intent'; instructions: string; options?: Record<string, string | null> }
interface Answer { id: string; value: unknown; confidence: number; probabilities?: Record<string, number> }

interface Decider {                      // rules, a decision model, or an LLM
  name: string;
  answer(state: string, questions: Question[]): Promise<(Answer | null)[]>;   // null = "not me", fall through
}

interface Handler<P, S> {                // the same function a click calls
  validate?(params: P, state: S): string | null;
  apply(params: P, state: S): { state: S; summary: string; undo?: () => S };
}

interface Guard { check(text: string, dir: 'in' | 'out'): Promise<{ ok: boolean; reason?: string }> }

interface TraceStep { stage: string; decider?: string; question?: Question; answer?: Answer; ms: number; cost?: number }

interface Effects<S> {
  register<P>(spec: ActionSpec<P>, handler: Handler<P, S>): void;
  dispatch(id: string, params: unknown, by: 'user' | 'agent'): { summary: string };      // clicks and agent
  handle(utterance: string, ctx: AppContext): Promise<{ reply: string; applied: string[]; trace: TraceStep[] }>;
  toJSONSchema(): object[];              // for AG-UI RunAgentInput.tools, MCP, or an LLM tool call
}
```

**Client side:** the catalogue and handlers, context providers, history and undo, the rules decider, the voice or chat surface, and the trace viewer.

**Agent service:** model keys, the decision-model and LLM deciders, the off-topic and output guards, the budget, run history, approvals for `risk: 'confirm'`, metrics and evals. The client never holds a model key.

**On the wire:** `toJSONSchema()` feeds AG-UI's per-run tools; context goes in AG-UI's context; applied steps come back as tool-call and state events; a confirmation is an interrupt. Where the service is server-to-server only, the app server relays, as VizPilot does today.

## Migration sketch

**Speech Craft.** Already on the first cut. Keep generators as actions (`build_house`, `add_waterfall`, `move_object`, `remove_object`), with `ref` parameters fed by the crosshair target, the player's position and recently named objects. Order the deciders rules → decision model → LLM. In multiplayer, `handle` runs on the game server so the catalogue and budget are shared and the world stays authoritative. Add an LLM-written block list later as one more action (`build_custom`) behind a confirm.

**VizPilot.** The catalogue already exists as `VizAction`; write `ActionSpec`s over it, with columns and chart types as `choice` options built from the dataset profile. The rules provider becomes the rules decider. `change_chart` stays the single changing tool on the service side, so nothing in the agents file has to change at first. Then try the decision model for the common one-step requests ("make it a pie", "group by continent") and keep the LLM loop for questions and multi-step changes. Measure both against the same messages before switching anything.

## Risks and open questions

- **Decision-model dependence.** Jev is early access, hosted by one vendor, and its speed and price figures are its own. The decider interface and fallthrough are the hedge; the LLM path must always work alone.
- **Expressiveness.** A discrete catalogue can't do what isn't in it. Does "build me a castle with four towers" need composition (a plan of several actions) in the core, or is an LLM-only action enough?
- **Multi-step requests.** "Move this tree and add a waterfall" needs segmenting. Independent per-question answers can't express "the second action depends on the first".
- **Too early to generalize.** Two apps is a thin base. Keep the library inside the Speech Craft repo until VizPilot uses it, then extract; the same rule MultiPaaS already follows for app libraries.
- **Protocol churn.** AG-UI and WebMCP are young. Keep the wire in an adapter, not in the core types.
- **Children.** If the game is for kids, the input and output guards and the fixed refusal matter more than the chooser, and voice data needs its own decisions.
- **Open:** where does undo live in multiplayer? Is a low-confidence answer a question back to the player, or a silent fall through to the LLM?

## Next actions

1. Finish `@speech-craft/effects` against the interfaces above, and record a trace for every utterance from day one. Those traces are the eval set.
2. Write the AG-UI adapter (`toJSONSchema`, context, interrupt for confirm) and the MultiPaaS adapter, and run Speech Craft through MultiPaaS with it.
3. Port VizPilot's catalogue and rules provider onto it, and compare rules, decision model and LLM on the same messages for accuracy, latency and cost. Extract the library into its own repo only if that port is clean.

## Sources

- AG-UI: https://docs.ag-ui.com/introduction · https://docs.ag-ui.com/concepts/tools · https://github.com/ag-ui-protocol/ag-ui
- CopilotKit: https://docs.copilotkit.ai/ · https://github.com/CopilotKit/CopilotKit
- Vercel AI SDK: https://ai-sdk.dev/docs/ai-sdk-ui/chatbot-tool-usage
- assistant-ui: https://www.assistant-ui.com/docs/guides/tools
- MCP Apps: https://modelcontextprotocol.io/docs/extensions/apps
- WebMCP: https://github.com/webmachinelearning/webmcp · https://developer.chrome.com/blog/webmcp-epp
- OpenAI Agents SDK: https://openai.github.io/openai-agents-python/
- Claude tool use: https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
- Pydantic AI deferred tools: https://pydantic.dev/docs/ai/tools-toolsets/deferred-tools/
- LangGraph interrupts: https://docs.langchain.com/oss/python/langgraph/interrupts
- Microsoft Agent Framework: https://learn.microsoft.com/en-us/agent-framework/overview/agent-framework-overview
- NLWeb: https://github.com/nlweb-ai/NLWeb
- Google ADK: https://adk.dev/ · A2UI: https://a2ui.org/
- kbar: https://github.com/timc1/kbar
- Apple App Intents: https://developer.apple.com/documentation/appintents (the page body didn't load; described from general knowledge)
- LiveKit Agents tools: https://docs.livekit.io/agents/build/tools/ · Pipecat function calling: https://docs.pipecat.ai/guides/learn/function-calling
- TypeSafe AI, Jev: https://typesafe.ai/blog/introducing-system-one-models-and-jev · https://docs.typesafe.ai/ · https://docs.typesafe.ai/primitives/choice.md · https://docs.typesafe.ai/patterns.md
- Mindcraft: https://github.com/mindcraft-bots/mindcraft
- T2BM, 3D Building Generation in Minecraft via Large Language Models: https://arxiv.org/abs/2406.08751 (abstract only)
- Talking-to-Build: https://arxiv.org/pdf/2507.20300 (snippet only)
- BuilderGPT: https://github.com/CyniaAI/BuilderGPT (snippet only)
- Semantic Router: https://thenewstack.io/semantic-router-and-its-role-in-designing-agentic-workflows/ (snippet only)
