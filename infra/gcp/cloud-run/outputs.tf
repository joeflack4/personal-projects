output "demo_urls" {
  description = "Public address of each demo."
  value       = { for name, svc in google_cloud_run_v2_service.demo : name => svc.uri }
}

# The values each deploying repo needs as GitHub Actions variables. None are secret.
output "github_repo_variables" {
  value = {
    GCP_PROJECT_ID     = var.project_id
    GCP_PROJECT_NUMBER = var.project_number
    GCP_REGION         = var.region
    GCP_WIF_PROVIDER   = google_iam_workload_identity_pool_provider.github.name
    GCP_DEPLOYER_SA    = google_service_account.demo["demo-deployer"].email
    GCP_BUILDER_SA     = google_service_account.demo["demo-builder"].email
    GCP_RUNTIME_SA     = google_service_account.demo["demo-runtime"].email
  }
}
