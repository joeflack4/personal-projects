# Google Cloud Run, as Terraform

The platform my portfolio demos run on: Cloud Run services, image storage, three limited
service accounts, and keyless sign-in from GitHub Actions. GitHub Actions still builds and
releases each app; this folder describes the platform under them.

The full write-up, including how to run the setup, is in
[docs/gcp-cloud-run-infra.md](../../../docs/gcp-cloud-run-infra.md).

| File | What |
|---|---|
| `versions.tf` | Terraform and provider versions; state kept in a private Cloud Storage bucket |
| `variables.tf`, `locals.tf` | Settings, and the list of demos |
| `apis.tf` | The Google services the setup needs |
| `service_accounts.tf` | `demo-deployer`, `demo-builder`, `demo-runtime`, with no keys |
| `workload_identity.tf` | Keyless sign-in from GitHub Actions |
| `artifact_registry.tf` | Image storage that keeps the newest 2 versions |
| `cloud_run.tf` | One public, scale-to-zero service per demo |
| `budget.tf` | Optional alert-only budget, off by default |
| `imports.tf` | Adopts resources that already exist. Delete after the first apply |
| `outputs.tf` | Demo addresses, and the values each deploying repo needs |
| `scripts/bootstrap-state-bucket.sh` | Creates the state bucket, once |
