# Personal projects

An index of my personal projects, plus the shared infrastructure they run on.
Some repos below are private; those links work only for me.

## Projects

| Complexity | Project | Description | Repo | Live |
|---|---|---|:---:|:---:|
| Fair | Genonaut | Recommender systems and perpetual generation for generative AI | [🔗](https://github.com/joeflack4/genonaut "Genonaut repo") | |
| Fair | CarePath | An AI-powered health record app: AI agents that fix missing lab results and review new ones with human approval, a console that checks what they did, an AI assistant that answers from the record, a help assistant that answers questions about the app from its user guide (MultiPaaS's support copilot), SMART on FHIR growth charts, and an HL7 v2 lab feed (all synthetic data) [[Article](docs/carepath.md)] | [🔗](https://github.com/joeflack4/CarePath "CarePath repo") | [🔗](https://jf4.dev/carepath "CarePath live demo") |
| Fair | MultiPaaS | One codebase for chatbots and agents in client apps: each client gets a separate copy with its own database and keys, and the service runs the model, applies rules, waits for a person where needed, limits cost and keeps history. Includes a support copilot that any app can add: ask its documentation questions in a chat, get answers with links to the passages used, and draft customer replies for a person to edit. It runs in CarePath, the Speech Craft wiki and Winnowbox. Comes with a dashboard for each copy, a control app for looking after clients and their copies, and a site for sign-up, plans and requests | [🔗](https://github.com/joeflack4/MultiPaaS "MultiPaaS repo") | |
| Fair | Mission Control (fork) | A dashboard for AI coding agents, by [Builderz Labs](https://github.com/builderz-labs/mission-control). My fork checks what agents say they finished, shows sessions and sub-agents as a tree, and tracks cost per skill [[Plan](https://github.com/joeflack4/mission-control-center/blob/main/docs/plan.md)] | [🔗](https://github.com/joeflack4/mission-control-center "Mission Control fork") | |
| Fair | My agent setup | How I run Claude Code agents on two computers and in the cloud: handing out work, control, failures and cost [[Article](docs/agent-setup.md)] | | |
| Fair | Speech Craft | A voxel sandbox game where you talk to a helper that builds and changes the world: a decision model picks from a typed list of actions, with multiplayer and a Windows build. Its [player wiki](https://jf4.dev/speech-craft-wiki) is a site of its own, with search and a help assistant that answers from the wiki with links to the exact section (MultiPaaS's support copilot) [[Game dev guide](projects/speech-craft/game-dev-guide/README.md)] [[Report](projects/speech-craft/agent-app-effects-report.md)] | [🔗](https://github.com/joeflack4/speech-craft "Speech Craft repo") | [🔗](https://jf4.dev/speech-craft-wiki "Speech Craft wiki, live") |
| Fair | VizPilot | Upload a dataset, see which charts suit it, and shape them by clicking or by asking an AI assistant that makes the same changes a click would. Includes a new version of Sigfried Gold's [TreeLike](https://sigfried.github.io/blog/treelike/) [[How it was built](projects/vizpilot/README.md)] | [🔗](https://github.com/jiggie-labs/vizpilot "VizPilot repo") | [🔗](https://jf4.dev/vizpilot "VizPilot live demo") |
| Fair | Winnowbox | A web app for your Gmail inbox: mail grouped by label, with buttons on each email that run your own Claude skills. Claude only suggests a label, and you confirm it. A help assistant answers questions about the app from its documentation (MultiPaaS's support copilot) | [🔗](https://github.com/joeflack4/winnowbox "Winnowbox repo") | |
| Fair | Agent Meeting (private) | A Mac app for a meeting-like call with an AI agent: share one window, talk or type, and get answers on screen and out loud. Spotting screen changes, hearing when you've finished talking and the voice all run on the Mac | [🔗](https://github.com/joeflack4/agent-meeting-app "agent-meeting-app repo") | |
| Fair | XFormTest | A tool for creating and running automated tests of XForms, the survey form format used by Open Data Kit | [🔗](https://github.com/PMA-2020/xform-test "XFormTest repo") | |
| Fair | Content Desk | An open source (MIT), local app for deciding what to post, and in what order: content ideas from GitHub issues beside the drafts, articles and videos on disk, with filters, an editor, priorities that sync back to GitHub, and a chat where a local Claude agent helps edit the posts | [🔗](https://github.com/joeflack4/content-desk "content-desk repo") | |
| Low | Agent skill costs | See what each of your Claude Code skills costs, across all your computers | [🔗](https://github.com/joeflack4/skill-costs "skill-costs repo") | [🔗](https://github.com/joeflack4/skill-costs/blob/main/docs/images/dashboard.jpg "Dashboard screenshot") |
| Low | WorkFlowy agent integration (private) | Lets AI agents read and work through a task backlog kept in WorkFlowy | [🔗](https://github.com/joeflack4/workflowy-agent-integration "workflowy-agent-integration repo") | |
| Low | Shared Claude skills (private) | My Claude Code skills, kept in sync with my Claude account | [🔗](https://github.com/joeflack4/shared-claude-skills "shared-claude-skills repo") | |
| Low | Seekr (private) | A web app for the job postings you track: upload them or link a Google Sheet, and see them clustered into role families (k-means), with a skill gap report and search. Anyone can sign up, and each account sees only its own data [[Article](docs/job-hunt.md)] | [🔗](https://github.com/joeflack4/job-hunt "job-hunt repo") | [🔗](https://jf4.dev/seekr "Seekr live app") |
| Low | Discord digest | Weekly summaries of busy Discord channels without a bot: background screenshots + on-device OCR, summarized by Claude | [🔗](discord-digest/) | |
| Low | Yearlift (private) | Research, a dashboard and an action plan on longevity: ranked papers, a map of the science, interventions and biomarkers, each claim with its sources, and a search of journals and trial registries for more. Informational only, not medical advice | [🔗](https://github.com/joeflack4/longevity "longevity repo") | [🔗](https://jf4.dev/longevity "Yearlift live demo") |
| Low | Security dashboard (private) | A dashboard for my own use: the security issues found in each of my apps and a fix proposed for each, in plain language | [🔗](https://github.com/joeflack4/security-dashboard "security-dashboard repo") | |

## Project Skills

Skills and technologies used in each project above. `make skills` lists them; `make skills-diff SINCE=<date or commit>` shows the new ones.

| Project | Skills |
|---|---|
| Genonaut | Python, FastAPI, SQLAlchemy, Alembic, Celery, Redis, PostgreSQL, ComfyUI, React, TypeScript, Vite, MUI, TanStack Query, Vitest, Playwright, pytest, Terraform, AWS (ECS, RDS, ElastiCache, ALB, ECR, S3, CloudFront, VPC, IAM), Docker, GitHub Actions |
| [CarePath](docs/carepath.md) | Python, FastAPI, React, TypeScript, Vite, Tailwind, Qwen3 (Hugging Face), torch, transformers, llama-cpp-python, SMART on FHIR, HL7 FHIR R4, HL7 v2 (MLLP), OAuth 2.0, LOINC, REST API, RAG, AI agents (tool calling, evaluation, outcome verification, human approval, guardrails, audit trails), Google Cloud Run, AWS (EKS, CloudFront, S3, IAM, VPC), Terraform, MongoDB, Docker, Kubernetes, GitHub Actions |
| MultiPaaS | Python, FastAPI, Pydantic AI, PostgreSQL, pgvector, RAG (hybrid search, cited answers), LLM evaluation, TypeScript, Node.js, React, Vite, Express, Hono, Zod, passkeys (WebAuthn), REST API, PyJWT, JSON Schema, pytest, Vitest, Playwright, Docker, Google Cloud Run, GitHub Actions, AI agents (tool calling, human approval, guardrails, cost limits, audit trails) |
| Mission Control (fork) | TypeScript, Next.js, React, Node.js, SQLite, AI agents (outcome verification, observability, cost tracking) |
| [My agent setup](docs/agent-setup.md) | Claude Code, AI agents, orchestration, MCP, skills, scheduled tasks, cost tracking |
| [Speech Craft](projects/speech-craft/README.md) | TypeScript, Three.js, WebGL, Node.js, WebSocket, Electron, Vite, Vitest, Jev (TypeSafe), Hugging Face Inference, whisper.cpp, Web Speech API, AI agents (typed action catalogue, decision models, guardrails, cost limits, decision trace) |
| [VizPilot](projects/vizpilot/README.md) | TypeScript, Node.js, Express, React, Vite, D3, Observable Plot, PostgreSQL (Neon), Vitest, Docker, Google Cloud Run, GitHub Actions, Hugging Face Inference, AI agents (tool calling, guardrails, cost limits) |
| Winnowbox | Python, FastAPI, React, TypeScript, PostgreSQL, Gmail API, Claude skills, Terraform, Docker, Google Cloud Run, GitHub Actions, pytest |
| Agent Meeting | Swift, SwiftUI, ScreenCaptureKit, speech recognition (SFSpeechRecognizer), Smart Turn v3, Kokoro-82M, Claude Code, AI agents (read-only tools, screenshots as context) |
| XFormTest | Java, Gradle, Maven, JavaRosa, XForms, ODK, Python, Sphinx, pyxform, Make |
| Agent skill costs | Python, Starlette, PostgreSQL, Tailwind, Docker, Google Cloud Run, Terraform, GitHub Actions, pytest |
| WorkFlowy agent integration | Python, MCP, Claude Code, AI agents |
| Shared Claude skills | Claude Code skills, Markdown, Git, GitHub |
| [Seekr](docs/job-hunt.md) | Python, FastAPI, Jinja2, PostgreSQL (Neon, row-level security), Google Identity Platform, scikit-learn (k-means), NumPy, SciPy, pytest, Make, Docker, Google Cloud Run, GitHub Actions |
| Discord digest | Python, uv, macOS Vision OCR, Claude Code skills, computer use, AI agents |
| Yearlift | Python, FastAPI, Jinja2, SQLAlchemy, PostgreSQL (Neon), SQLite, argon2, httpx, Europe PMC, PubMed, OpenAlex, Crossref and ClinicalTrials.gov APIs, pytest, Docker, Google Cloud Run, GitHub Actions |
| Security dashboard | Node.js, Express, Docker, Google Cloud Run, GitHub Actions |
| Content Desk | Python, FastAPI, SQLAlchemy, Alembic, SQLite, GitHub GraphQL API, React, TypeScript, Vite, TanStack Table, pytest, Vitest, Playwright, launchd, Claude Code skills, Claude Code CLI (headless, streaming JSON, resumed sessions), Model Context Protocol (MCP) server over HTTP, server-sent events (SSE), AI agents (tool design, guardrails, least-privilege permissions, streaming, undo), GitHub Actions, gitleaks, Content Security Policy |

## Contributions

Open source projects I've contributed to.

| Project | Description | Repo |
|---|---|:---:|
| darkmatter | A visual interface for interpreting high-dimensional data | [🔗](https://github.com/darkshapes/darkmatter "darkmatter repo") |
| setuptools | The build and packaging system for Python | [🔗](https://github.com/pypa/setuptools "setuptools repo") |
| LinkML | A modeling language and toolkit for describing and validating linked data | [🔗](https://github.com/linkml/linkml "LinkML repo") |
| SSSOM | A standard and Python toolkit ([sssom-py](https://github.com/mapping-commons/sssom-py)) for sharing mappings between ontologies | [🔗](https://github.com/mapping-commons/sssom "SSSOM repo") |
| Ontology Access Kit | A Python library and command line tool for working with ontologies | [🔗](https://github.com/INCATools/ontology-access-kit "Ontology Access Kit repo") |
| json-to-graphql-query | A JavaScript module that turns objects into GraphQL query syntax | [🔗](https://github.com/vkolgi/json-to-graphql-query "json-to-graphql-query repo") |
| JavaRosa | The core Java library behind many Open Data Kit (ODK) form tools | [🔗](https://github.com/getodk/javarosa "JavaRosa repo") |
| IJavascript | A JavaScript kernel for Jupyter notebooks | [🔗](https://github.com/n-riesco/ijavascript "IJavascript repo") |

## Infrastructure
The [Terraform for the Google Cloud Run setup](infra/gcp/cloud-run/) that hosts smaller apps. Bigger apps get their own infra (e.g. EKS).

## Docs
- [Google Cloud Run infrastructure](docs/gcp-cloud-run-infra.md): how the small apps are hosted, why it's built this way, and how to run the setup.

## Issues

[Issues](https://github.com/joeflack4/personal-projects/issues). For Joe: the [board](https://jf4.dev/projects-board), and the [private board](https://jf4.dev/projects-private-board) with its [private repo](https://github.com/joeflack4/personal-projects-private) for security, accounts and hosting.
