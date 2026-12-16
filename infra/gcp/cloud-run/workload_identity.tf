# Lets GitHub Actions sign in to Google without a stored key.
resource "google_iam_workload_identity_pool" "github" {
  workload_identity_pool_id = "github"
  display_name              = "GitHub Actions"

  depends_on = [google_project_service.enabled]
}

resource "google_iam_workload_identity_pool_provider" "github" {
  workload_identity_pool_id          = google_iam_workload_identity_pool.github.workload_identity_pool_id
  workload_identity_pool_provider_id = "github"

  attribute_mapping = {
    "google.subject"                = "assertion.sub"
    "attribute.repository_owner_id" = "assertion.repository_owner_id"
  }

  # Only joeflack4's repos, only their main branch, only on push or a manual run.
  attribute_condition = "assertion.repository_owner_id=='${var.github_owner_id}' && assertion.ref=='refs/heads/main' && assertion.event_name in ['push', 'workflow_dispatch']"

  oidc {
    issuer_uri = "https://token.actions.githubusercontent.com/"
  }
}

resource "google_service_account_iam_member" "github_deploys_as_deployer" {
  service_account_id = google_service_account.demo["demo-deployer"].name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/projects/${var.project_number}/locations/global/workloadIdentityPools/${google_iam_workload_identity_pool.github.workload_identity_pool_id}/attribute.repository_owner_id/${var.github_owner_id}"
}
