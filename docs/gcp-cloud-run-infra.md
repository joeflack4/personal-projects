# Hosting portfolio demos on Google Cloud Run, with Terraform

My job-hunt demos are small full-stack apps that need a public `https://` address, should cost
close to nothing when nobody is looking at them, and should deploy themselves when I merge to
`main`. This article explains the setup that does that, why it's shaped this way, and how to
run it. The Terraform is in [infra/gcp/cloud-run](../infra/gcp/cloud-run/).

## The short version

- Each demo is a container on **Cloud Run**. It sleeps when idle and wakes on the first request,
  so a quiet demo costs about nothing.
- **GitHub Actions** tests each changed demo, starts its container, and deploys it on merge to `main`.
- GitHub signs in to Google with **workload identity federation**: a short-lived token, no stored key.
- **Terraform** describes the platform (accounts, permissions, sign-in, image storage, the services
  themselves). It doesn't release app code. That stays in each demo repo's workflow.

## How the pieces fit

```
 demo repo (main) ──push──▶ GitHub Actions
                              │ 1. test, build, start the container
                              │ 2. exchange GitHub's OIDC token ──▶ Workload identity pool "github"
                              │                                        (only joeflack4's repos, main, push/manual)
                              ▼
                         acts as demo-deployer
                              │ gcloud run deploy --source
                              ▼
                 Cloud Build (as demo-builder) ──image──▶ Artifact Registry
                              │                           cloud-run-source-deploy (keeps newest 2)
                              ▼
                 Cloud Run service (runs as demo-runtime, no permissions)
                 public, 0 to 1 instance, 1 CPU, 512 MiB
```

## What Terraform manages

| Piece | Resource | Notes |
|---|---|---|
| Google services | `google_project_service` | Cloud Run, Cloud Build, Artifact Registry, IAM, IAM Credentials, STS. Never switched off by a destroy |
| Deployer account | `google_service_account` + roles | `run.admin`, `run.sourceDeveloper`, `serviceusage.serviceUsageConsumer`; may act as the other two accounts and nothing else |
| Builder account | `google_service_account` + role | `run.builder` only |
| Runtime account | `google_service_account` | No roles. A compromised demo can't touch anything else |
| Keyless sign-in | `google_iam_workload_identity_pool` and `_provider` | Trusts GitHub's OIDC issuer only for one numeric owner ID, only `refs/heads/main`, only `push` and `workflow_dispatch` |
| Image storage | `google_artifact_registry_repository` | Keeps the 2 newest versions of each image, deletes older ones after a day |
| Demos | `google_cloud_run_v2_service` | Public, scale to zero, at most 1 instance, deletion protection on |
| Alert budget | `google_billing_budget` | Optional and off by default |

## Who owns what

Two tools touch the same Cloud Run services, so the boundary matters.

| Thing | Owner |
|---|---|
| Size, scaling, public access, which account a service runs as | Terraform |
| The container image, environment variables, new revisions | GitHub Actions. Terraform's `ignore_changes` covers these, so a `terraform apply` never rolls a demo back |
| The project, its billing link, the Cloud Run spend cap | The Google Cloud console. Terraform has no resource for a spend cap, and creating projects with Terraform needs a Google Cloud organization |
| GitHub repo variables (`GCP_*`) in each demo repo | That repo. `terraform output github_repo_variables` prints the values |

## Design choices

- **Scale to zero, one instance.** `min_instance_count = 0` keeps idle cost near zero.
  `max_instance_count = 1` caps the worst case and lets simple demos keep sessions in memory.
  The trade-off is a cold start of a second or two after a quiet spell.
- **No keys anywhere.** A JSON key for a service account is the classic leak. Workload identity
  federation swaps GitHub's signed, short-lived token for short-lived Google credentials.
- **Owner ID, not owner name.** The trust condition uses the numeric GitHub ID, because a deleted
  or renamed account name could be registered by someone else.
- **Least privilege.** Three accounts, each with only what its step needs. The runtime account has nothing.
- **Non-authoritative IAM.** `*_iam_member` resources add bindings and leave every other binding
  alone, so Terraform can't accidentally lock anyone out.
- **State in a private bucket.** State can contain sensitive details, so it lives in a versioned
  Cloud Storage bucket with public access prevention, never in Git.
- **Project identifiers kept out of the repo.** The project ID and number are inputs, stored as
  GitHub secrets and in a git-ignored `terraform.tfvars`.

## Cost

With scale to zero, a handful of demos with light traffic come to about $0 a month; the free
allowance covers it. The real guard is a **spend cap** on Cloud Run (set in the Billing console),
which pauses Cloud Run when reached. Two caveats: it isn't instant, and it doesn't cover image
storage or builds, which is what the optional alert-only budget in `budget.tf` is for.

## How to run the setup

You need: a Google Cloud project with billing linked, **Owner** on it, and Terraform 1.7 or later
(OpenTofu 1.7+ works too). [Cloud Shell](https://shell.cloud.google.com) has all of this, and
you're already signed in there.

### 1. Get the code and your settings

```bash
git clone https://github.com/joeflack4/personal-projects.git
cd personal-projects/infra/gcp/cloud-run
cp terraform.tfvars.example terraform.tfvars    # fill in project_id and project_number
gcloud config set project YOUR-PROJECT-ID
```

The real values are in this repo's GitHub secrets (`TF_VAR_PROJECT_ID`, `TF_VAR_PROJECT_NUMBER`,
`TF_STATE_BUCKET`). The project number is on the console's dashboard, or:
`gcloud projects describe YOUR-PROJECT-ID --format='value(projectNumber)'`.

### 2. Create the state bucket (once)

```bash
PROJECT_ID=YOUR-PROJECT-ID bash scripts/bootstrap-state-bucket.sh
cp backend.hcl.example backend.hcl              # set bucket = "YOUR-PROJECT-ID-tfstate"
terraform init -backend-config=backend.hcl
```

### 3a. Adopting a setup that already exists

This is the path for my current project, which a shell script set up before Terraform.
`imports.tf` tells Terraform to take over the existing resources instead of creating them.

```bash
terraform plan -out tfplan
```

Read the plan. A good one shows about 21 resources to **import**, 0 to add and 0 to destroy.
A few small in-place changes are normal the first time: a default that Google filled in and the
files don't spell out. For each, copy Google's value into the `.tf` file and plan again, or accept
it if it's harmless. **If the plan wants to destroy or replace anything, stop and find out why.**

```bash
terraform apply tfplan
git rm imports.tf && git commit -m "Drop import blocks after adoption"
terraform plan                                  # should say: No changes
```

### 3b. Starting from an empty project

Delete `imports.tf` first, since there's nothing to import. Then:

```bash
terraform plan -out tfplan                      # everything shows as "to add"
terraform apply tfplan
terraform output github_repo_variables
```

Set those values as **variables** (not secrets) in each demo repo, under Settings → Secrets and
variables → Actions → Variables. Then set the spend cap in the Billing console. The first
deploy from each demo repo replaces the placeholder image with the real app.

### 4. Everyday changes

- **Add a demo:** add its service name to `demos` in `variables.tf`, then plan and apply.
  Terraform creates the service with a placeholder image, and the demo repo's next deploy fills it.
- **Retire a demo:** set `deletion_protection = false` for it and apply, then remove it from
  `demos` and apply again. Also remove it from the demo repo's workflow, or its next deploy brings it back.
- **Turn on the alert budget:** set `create_alert_budget = true` and `billing_account_id` in
  `terraform.tfvars`. You need permission on the billing account.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| `terraform init` can't find the bucket | Step 2 wasn't run, or `backend.hcl` names another bucket |
| Plan wants to replace a Cloud Run service | A field that forces replacement differs from Google's value. Match it in `cloud_run.tf`; never apply a replacement of a live demo |
| A demo works but Terraform shows an image change | `ignore_changes` is missing a field the deploy sets. Add it rather than applying |
| GitHub deploys suddenly can't sign in | The provider's attribute condition changed, or the deploy ran from a branch other than `main` |
| Every demo is down at once | The spend cap paused Cloud Run. Check Billing |

## Further reading

- [What is Terraform?](https://developer.hashicorp.com/terraform/intro)
- [Google provider documentation](https://registry.terraform.io/providers/hashicorp/google/latest/docs)
- [Import blocks](https://developer.hashicorp.com/terraform/language/import)
- [Workload identity federation with deployment pipelines](https://cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines)
- [Cloud Run pricing](https://cloud.google.com/run/pricing)
