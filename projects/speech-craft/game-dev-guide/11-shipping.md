# 11. Shipping

**What you'll understand after this**

- Which places you can publish to, and the effort each takes
- What launching on Steam involves
- Which platforms suit a children's game
- Which legal topics to look up before children use it
- What the GPL means for a game

## Where to publish

| Place | Effort from here | Notes |
|---|---|---|
| Web link | Low | Already the natural home. Needs a server that keeps sockets open |
| Windows app | Low | The `desktop` folder wraps the game with Electron |
| itch.io | Low | Friendly to small games; web or download; no review queue to speak of |
| Chromebook | Low | It's the web version. Test on a slow machine |
| Mac, Linux | Low to medium | Same wrapper. Mac needs a paid developer account for signing |
| Steam | Medium | Fee, store page, review, waiting periods |
| Tablet and phone | Medium to high | Touch controls, performance, store rules |
| Consoles | High | Approved developer account, special hardware, a different technology |

**For a children's game**, start with the web and Chromebooks, because schools use them and nothing needs installing. Tablets come next: they're what many younger children have, and voice helps where typing is hard. They need touch controls and a lighter render distance.

## Hosting a web game

The client is static files, so a CDN will do. The server is the special part. It holds the world in memory and keeps connections open for an hour. Check three things in any host: does it support WebSockets, does it cut long connections, and what happens to the world on a restart or a deploy?

On platforms that add instances automatically, set the maximum to one until you have rooms. Two instances would be two separate worlds with the same address. Clients should reconnect by themselves, because connections will drop.

## Desktop: Electron or Tauri

**Electron** ships Chromium and Node with your app. The download is large, commonly over 100 MB, and it draws the same way on every computer. Your Node server can run inside it. **Tauri** uses the browser component that the operating system already has. It's far smaller, but behaviour varies between systems, and WebGL
performance and speech features are exactly where it varies.

For a game, sameness is worth the megabytes. Speech Craft's wrapper, [`desktop/main.cjs`](https://github.com/joeflack4/speech-craft/blob/main/desktop/main.cjs), starts the game server on a local port and opens a window on it.

Unsigned Windows programs show a SmartScreen warning that scares people away. A code-signing certificate, or a store, solves it.

## Steam in outline

```mermaid
flowchart LR
  A["Join Steamworks: identity, tax, bank"] --> B["Pay the app fee"]
  B --> C["Store page: text, images, trailer"]
  C --> D["Page review, then Coming soon"]
  D --> E["Upload builds with SteamPipe"]
  E --> F["Build review"]
  F --> G["Release"]
  D -.->|"collect wishlists for months"| G
```

- **Fee:** $100 per app at the time of writing. It isn't refundable, but it's paid back once the game has earned $1,000.
- **Waiting:** 21 days between paying and release for your first titles, and the Coming soon page must be public for at least two weeks.
- **Builds:** you upload **depots** (sets of files, for example one per operating system). A build combines them, and **branches** let testers get one version and the public another.
- **AI disclosure:** Steam's content survey asks about generative AI. For content generated while playing, it asks what guardrails you have. The helper needs an answer there, and the catalogue is a good one.
- **What sells it:** the first image, the first five seconds of the trailer, and wishlists. Open the page long before release.

A Steam player expects the game to work offline or at least without a surprise. Decide what the helper does with no connection. Rules only is a fair answer.

## Children, privacy and ratings

**This isn't legal advice. The rules change and depend on the country. Check the current text, and ask a lawyer before you launch to children.**

Topics to look up:

- **COPPA (United States):** covers services directed to children under 13, or that know they have such users. It requires a parent's verifiable consent before collecting personal information, and a recording of a child's voice can count as that.
- **GDPR and UK rules:** the age for consent to online services is between 13 and 16, depending on the country. The UK also has a design code for services that children are likely to use.
- **Age ratings:** ESRB, PEGI and others. Digital stores often use the IARC questionnaire, which gives several ratings at once. Online chat affects the result.
- **App stores:** Apple and Google have extra rules for children's categories, including limits on ads and trackers.

Design choices that make all of it easier:

- No accounts. A made-up display name is enough.
- Don't keep voice recordings. Turn them into text, use them, discard them.
- Know every company that receives the text or audio, and say so plainly.
- Make chat with strangers off by default. Private rooms first, or ready-made phrases. Speech Craft lets players write to each other with `/say`. Names and messages go through fixed patterns for rudeness, private details and worrying messages. That is a first net and not a complete one: patterns miss new spellings and other languages, and there is no way yet to report or block someone.
- If you do offer open chat, you need filtering, reporting, blocking and a person who reads the reports.

The simplest first release is one where a parent hosts a private world for people they know.

## The GPL and games

The GPL lets anyone use, study, change and share the program. If they pass on a changed version, they must offer its source under the same terms.

- **You may sell it.** Buyers may also share it. Some games do both: free source, paid convenient builds.
- **Running a changed server isn't passing it on.** Someone could host a modified Speech Craft without publishing the changes. The **AGPL** exists to close that gap.
- **Assets can have their own licence.** Code under the GPL with art under a Creative Commons licence is common. State both clearly.
- **Stores can conflict.** Steam's SDK is closed, and some app stores add terms that clash with the GPL. As the only copyright holder, you can grant an exception. Once others contribute, you need their agreement, so decide how contributions work early.
- **Dependencies must fit.** MIT licensed libraries such as Three.js are fine.

## Playtesting

Watch someone play without helping. Don't explain, don't defend. Write down where they stop, what they say to the helper, and when they smile. Five people will show you most of the big problems.

With children, a parent should be present and agree beforehand. Children rarely tell you that something is confusing. They just wander off, and that's your data.

Ask "what were you trying to do?" and not "did you like it?" People are kind about the second.

## Try it

1. Build the Windows version and run it on a computer without developer tools. What does Windows say about it?
2. List every place where a player's words or voice go, including outside companies. This is the first draft of your privacy page.
3. Write the first sentence and choose the first screenshot of a store page. If that's hard, the game's idea needs sharpening.
4. Do one playtest and find the three moments where the player hesitated.

## Go deeper

- [Steamworks: getting started](https://partner.steamgames.com/doc/gettingstarted), [Steam Direct fee](https://partner.steamgames.com/steamdirect), [content survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey), [uploading builds](https://partner.steamgames.com/doc/sdk/uploading)
- [itch.io creator guide](https://itch.io/docs/creators/getting-started)
- [Electron](https://www.electronjs.org/docs/latest/) and [Tauri](https://v2.tauri.app/)
- [FTC page on the COPPA rule](https://www.ftc.gov/legal-library/browse/rules/childrens-online-privacy-protection-rule-coppa), [ESRB](https://www.esrb.org/), [IARC](https://www.globalratings.com/)
- [GPL 3.0 in brief](https://choosealicense.com/licenses/gpl-3.0/)

Previous: [Performance and debugging](10-performance-and-debugging.md) | [Contents](README.md) | Next: [A learning path](12-learning-path.md)
