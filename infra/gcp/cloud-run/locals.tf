locals {
  services = toset([
    "run.googleapis.com",
    "cloudbuild.googleapis.com",
    "artifactregistry.googleapis.com",
    "iam.googleapis.com",
    "iamcredentials.googleapis.com",
    "sts.googleapis.com",
  ])

  # What each limited account may do in the project. demo-runtime gets nothing.
  project_roles = {
    "deployer-run-admin"       = { account = "demo-deployer", role = "roles/run.admin" }
    "deployer-source-dev"      = { account = "demo-deployer", role = "roles/run.sourceDeveloper" }
    "deployer-usage-consumer"  = { account = "demo-deployer", role = "roles/serviceusage.serviceUsageConsumer" }
    "builder-run-builder"      = { account = "demo-builder", role = "roles/run.builder" }
  }

  # The deployer may act as the builder and runtime accounts, and nothing else.
  act_as = toset(["demo-builder", "demo-runtime"])

  sa_email = { for a in ["demo-deployer", "demo-builder", "demo-runtime"] : a => "${a}@${var.project_id}.iam.gserviceaccount.com" }
}
