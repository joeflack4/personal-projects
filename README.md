# Personal projects

An index of my personal projects, plus the shared infrastructure they run on.
Some repos below are private; those links work only for me.

## Projects

| Project | Description | Repo | Demo |
|---|---|:---:|:---:|
| Genonaut | Recommender systems and perpetual generation for generative AI | [🔗](https://github.com/joeflack4/genonaut "Genonaut repo") | |
| CarePath | An AI assistant backend that helps patients understand their health history and upcoming care | [🔗](https://github.com/joeflack4/CarePath "CarePath repo") | |
| skill-costs | See what each of your Claude Code skills costs, across all your computers | [🔗](https://github.com/joeflack4/skill-costs "skill-costs repo") | |
| job-hunt-demo-projects-bch-fullstack-js (private) | Healthcare demo apps (a SMART on FHIR growth chart and an HL7 v2 lab feed dashboard), deployed to Cloud Run | [🔗](https://github.com/joeflack4/job-hunt-demo-projects-bch-fullstack-js "Job-hunt demos repo") | [🔗](https://bch-growth-chart-358109219573.us-central1.run.app "Growth chart demo") [🔗](https://bch-lab-feed-358109219573.us-central1.run.app "Lab feed demo") |
| workflowy-agent-integration (private) | Lets AI agents read and work through a task backlog kept in WorkFlowy | [🔗](https://github.com/joeflack4/workflowy-agent-integration "workflowy-agent-integration repo") | |
| shared-claude-skills (private) | My Claude Code skills, kept in sync with my Claude account | [🔗](https://github.com/joeflack4/shared-claude-skills "shared-claude-skills repo") | |
| job-hunt (private) | Job postings I track, clustered into role families (k-means) with a skill gap report, served as a web app over SQLite that rebuilds when the data changes. [Skills](#job-hunt) | [🔗](https://github.com/joeflack4/job-hunt "job-hunt repo") | |
| discord-digest | Weekly summaries of busy Discord channels without a bot: background screenshots + on-device OCR, summarized by Claude | [🔗](discord-digest/) | |

## Project details

### job-hunt

A plain-text corpus of the job postings I track, with analyses and a web app on top: a map of role families from clustering the postings, a skill gap report against my résumé, and full-text search. A pipeline rebuilds a SQLite database from the postings and redeploys the app to Cloud Run only when the inputs change.

**Statistics and machine learning**
- k-means clustering, with k chosen by the mean silhouette score (cosine distance) and a penalty for very small clusters
- TF-IDF text vectorisation (unigrams and bigrams, sublinear term frequency, document-frequency cut-offs)
- Truncated SVD (latent semantic analysis) for dimensionality reduction
- t-SNE for 2D embedding and visualisation
- Feature engineering: IDF-weighted binary skill vectors, L2 normalisation, weighted concatenation of text and skill features
- Lift (enrichment) analysis, P(skill | cluster) / P(skill), with minimum support thresholds, to name clusters
- Weighted demand scoring, a greedy set-coverage optimisation that ranks which skill to learn next, and co-occurrence matrices
- Reproducible analysis: fixed random seeds, input hashing, deterministic builds

**Statistical and data libraries**
- scikit-learn (`KMeans`, `silhouette_score`, `TfidfVectorizer`, `TruncatedSVD`, `TSNE`)
- NumPy, SciPy
- matplotlib (charts)
- SQLite with FTS5 full-text search (BM25 ranking)

**Engineering**
- Python, FastAPI, Jinja2, vanilla JavaScript and SVG data visualisation
- Regex-based skill extraction from a controlled vocabulary
- pytest, Docker, Google Cloud Run, GitHub Actions (keyless Workload Identity Federation, path-based change detection)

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
