# Personal projects

An index of my personal projects, plus the shared infrastructure they run on.
Some repos below are private; those links work only for me.

## Projects

| Project | Description | Repo | Demo |
|---|---|:---:|:---:|
| Genonaut | Recommender systems and perpetual generation for generative AI | [🔗](https://github.com/joeflack4/genonaut "Genonaut repo") | |
| CarePath | An AI assistant backend that helps patients understand their health history and upcoming care | [🔗](https://github.com/joeflack4/CarePath "CarePath repo") | |
| Agent skill costs | See what each of your Claude Code skills costs, across all your computers | [🔗](https://github.com/joeflack4/skill-costs "skill-costs repo") | [🔗](https://github.com/joeflack4/skill-costs/blob/main/docs/images/dashboard.jpg "Dashboard screenshot") |
| Healthcare demo apps (private) | Demo apps (a SMART on FHIR growth chart and an HL7 v2 lab feed dashboard), deployed to Cloud Run | [🔗](https://github.com/joeflack4/job-hunt-demo-projects-bch-fullstack-js "Job-hunt demos repo") | [🔗](https://bch-growth-chart-358109219573.us-central1.run.app "Growth chart demo") [🔗](https://bch-lab-feed-358109219573.us-central1.run.app "Lab feed demo") |
| WorkFlowy agent integration (private) | Lets AI agents read and work through a task backlog kept in WorkFlowy | [🔗](https://github.com/joeflack4/workflowy-agent-integration "workflowy-agent-integration repo") | |
| Shared Claude skills (private) | My Claude Code skills, kept in sync with my Claude account | [🔗](https://github.com/joeflack4/shared-claude-skills "shared-claude-skills repo") | |
| [Job hunt dashboard](docs/job-hunt.md) (private) | Job postings I track, clustered into role families (k-means) with a skill gap report, served as a web app over SQLite that rebuilds when the data changes. | [🔗](https://github.com/joeflack4/job-hunt "job-hunt repo") | |
| Discord digest | Weekly summaries of busy Discord channels without a bot: background screenshots + on-device OCR, summarized by Claude | [🔗](discord-digest/) | |
| XFormTest | A tool for creating and running automated tests of XForms, the survey form format used by Open Data Kit | [🔗](https://github.com/PMA-2020/xform-test "XFormTest repo") | |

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

The [Terraform for the Google Cloud Run setup](infra/gcp/cloud-run/) that hosts my demos.

## Docs

- [Google Cloud Run infrastructure](docs/gcp-cloud-run-infra.md): how the demos are hosted, why it's built this way, and how to run the setup.
