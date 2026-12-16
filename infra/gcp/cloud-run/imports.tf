# Adopts what deploy/setup-gcp.sh and the first deploys already created, so nothing is recreated.
# Delete this file after the first successful apply. Keep the list to things that exist today:
# a new demo added to var.demos later is created by Terraform, not imported.

locals {
  existing_demos = ["bch-growth-chart", "bch-lab-feed"]
}

import {
  for_each = local.services
  to       = google_project_service.enabled[each.value]
  id       = "${var.project_id}/${each.value}"
}

import {
  for_each = local.sa_email
  to       = google_service_account.demo[each.key]
  id       = "projects/${var.project_id}/serviceAccounts/${each.value}"
}

import {
  for_each = local.project_roles
  to       = google_project_iam_member.demo[each.key]
  id       = "${var.project_id} ${each.value.role} serviceAccount:${local.sa_email[each.value.account]}"
}

import {
  for_each = local.act_as
  to       = google_service_account_iam_member.deployer_acts_as[each.value]
  id       = "projects/${var.project_id}/serviceAccounts/${local.sa_email[each.value]} roles/iam.serviceAccountUser serviceAccount:${local.sa_email["demo-deployer"]}"
}

import {
  to = google_iam_workload_identity_pool.github
  id = "projects/${var.project_id}/locations/global/workloadIdentityPools/github"
}

import {
  to = google_iam_workload_identity_pool_provider.github
  id = "projects/${var.project_id}/locations/global/workloadIdentityPools/github/providers/github"
}

import {
  to = google_service_account_iam_member.github_deploys_as_deployer
  id = "projects/${var.project_id}/serviceAccounts/${local.sa_email["demo-deployer"]} roles/iam.workloadIdentityUser principalSet://iam.googleapis.com/projects/${var.project_number}/locations/global/workloadIdentityPools/github/attribute.repository_owner_id/${var.github_owner_id}"
}

import {
  to = google_artifact_registry_repository.cloud_run_source_deploy
  id = "projects/${var.project_id}/locations/${var.region}/repositories/cloud-run-source-deploy"
}

import {
  for_each = toset(local.existing_demos)
  to       = google_cloud_run_v2_service.demo[each.value]
  id       = "projects/${var.project_id}/locations/${var.region}/services/${each.value}"
}
