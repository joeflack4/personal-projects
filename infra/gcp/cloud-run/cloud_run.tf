# One Cloud Run service per demo. Terraform owns its shape; GitHub Actions owns what runs in it.
resource "google_cloud_run_v2_service" "demo" {
  for_each = var.demos

  name     = each.key
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"

  # Public: anyone can open the address (same as --no-invoker-iam-check).
  invoker_iam_disabled = true

  # Blocks terraform destroy and replacements. Turn off deliberately to retire a demo.
  deletion_protection = true

  template {
    service_account                  = google_service_account.demo["demo-runtime"].email
    max_instance_request_concurrency = 40

    # Sleeps when idle, never more than one copy: this is what keeps the cost near zero.
    scaling {
      min_instance_count = 0
      max_instance_count = 1
    }

    containers {
      # Placeholder, used only when Terraform creates a brand-new service. Deploys replace it.
      image = "us-docker.pkg.dev/cloudrun/container/hello"

      resources {
        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
        cpu_idle = true
      }
    }
  }

  lifecycle {
    # Every gcloud run deploy changes these. Ignoring them stops Terraform from rolling a demo back.
    ignore_changes = [
      client,
      client_version,
      annotations,
      labels,
      template[0].revision,
      template[0].labels,
      template[0].annotations,
      template[0].containers[0].image,
      template[0].containers[0].env,
      template[0].containers[0].name,
    ]
  }

  depends_on = [google_project_service.enabled]
}
