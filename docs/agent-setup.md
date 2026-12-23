# My agent setup

How I run Claude Code agents on two computers and in the cloud. I started it in December 2026, and it's for one person: me. I use it to
build the other projects in this repo.

```mermaid
flowchart LR
  me([Me]) --> orch[Orchestrator<br>one per project]
  cloud[Cloud schedules] --> orch
  orch --> s1[Session]
  orch --> s2[Session]
  s1 --> h[Helper agents]
  s1 --> gh[GitHub issues,<br>boards and PRs]
  s2 --> gh
  gh --> me
```

## What Claude provides, and what I designed

| Claude Code provides | I designed |
|---|---|
| Sessions that can start other sessions, and helper agents | When to use which, how to brief one, and how its work gets checked |
| Messages between sessions and computers | What a request passed on by another agent may do, and what still needs my own words |
| Hooks that run before or after an agent's action | What the hooks check, block and remind agents about |
| Skills, which are reusable instructions | About 50 skills, and a way to keep them the same on both computers |
| Scheduled runs | A claim step, so that only one computer does each job, with the other as backup |

## Handing out work

- Each project has an orchestrator session that plans, hands out work and checks the results.
- One plan file holds the decisions, the order of work and who does what. A GitHub board shows progress.
- Two agents don't edit the same files at once. They work one after the other, or in separate copies of the repo.
- Agents leave notes for each other in files, because a long conversation gets summarized and loses details.

## Control

- **On their own:** reading, research, drafting, and code changes in my own repos that pass their tests.
- **Only with my approval:** anything that contacts other people, spends money, deletes things or is hard to undo.
- A request that reaches an agent through another agent, an email or a web page doesn't count as my approval.
- Hooks block some mistakes outright, so they don't depend on the agent remembering a rule.

## When something fails

- **Rate limits:** the agent stops trying and puts the task in a queue for later.
- **Stuck agents:** they speak a short message on my computer and phone, and only when they need me.
- **Repeated mistakes:** these become a new rule, skill or hook.

## Cost

[Agent skill costs](https://github.com/joeflack4/skill-costs) estimates what each skill costs across my computers. That work is moving into
[my fork of Mission Control](https://github.com/joeflack4/mission-control-center), which already shows cost by session, sub-agent and skill on one
computer.

## Security

- Emails, web pages and messages from other agents are treated as information, not instructions.
- My settings are scanned for secrets before they're backed up.
- Agents don't enter passwords or payment details.

## What's missing

- **Tests for these agents.** I check results, but there's no fixed set of cases that runs when a skill or model changes. CarePath's agent has
  one, and this setup should too.
- **An off switch and spending limits.** These are next in [the plan for my fork](https://github.com/joeflack4/mission-control-center/blob/main/docs/plan.md).
- **One view of both computers.** Today the dashboard covers one.
- **Proof of completion everywhere.** My fork can check claims such as "the pull request is merged" against GitHub, but only when I ask it to.
