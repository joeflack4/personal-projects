# Seekr (job hunt dashboard)

Repo: [job-hunt](https://github.com/joeflack4/job-hunt) (private). Live: [jf4.dev/seekr](https://jf4.dev/seekr).

Since this was written, the dashboard has become Seekr, a web app that anyone can sign up to: each account brings its own postings, kept apart in Postgres with row-level security. What follows describes the first, single-user version.

A plain-text corpus of the job postings I track, with analyses and a web app on top: a map of role families from clustering the postings, a skill gap report against my résumé, and full-text search. A pipeline rebuilds a SQLite database from the postings and redeploys the app to Cloud Run only when the inputs change.

## Statistics and machine learning
- k-means clustering, with k chosen by the mean silhouette score (cosine distance) and a penalty for very small clusters
- TF-IDF text vectorisation (unigrams and bigrams, sublinear term frequency, document-frequency cut-offs)
- Truncated SVD (latent semantic analysis) for dimensionality reduction
- t-SNE for 2D embedding and visualisation
- Feature engineering: IDF-weighted binary skill vectors, L2 normalisation, weighted concatenation of text and skill features
- Lift (enrichment) analysis, P(skill | cluster) / P(skill), with minimum support thresholds, to name clusters
- Weighted demand scoring, a greedy set-coverage optimisation that ranks which skill to learn next, and co-occurrence matrices
- Reproducible analysis: fixed random seeds, input hashing, deterministic builds

## Statistical and data libraries
- scikit-learn (`KMeans`, `silhouette_score`, `TfidfVectorizer`, `TruncatedSVD`, `TSNE`)
- NumPy, SciPy
- matplotlib (charts)
- SQLite with FTS5 full-text search (BM25 ranking)

## Engineering
- Python, FastAPI, Jinja2, vanilla JavaScript and SVG data visualisation
- Regex-based skill extraction from a controlled vocabulary
- pytest, Docker, Google Cloud Run, GitHub Actions (keyless Workload Identity Federation, path-based change detection)
