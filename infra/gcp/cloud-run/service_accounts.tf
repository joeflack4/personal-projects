# Three limited accounts, none with keys.
resource "google_service_account" "demo" {
  for_each = local.sa_email

  account_id   = each.key
  display_name = each.key

  depends_on = [google_project_service.enabled]
}

# Non-authoritative grants: they add these bindings and leave every other binding alone.
resource "google_project_iam_member" "demo" {
  for_each = local.project_roles

  project = var.project_id
  role    = each.value.role
  member  = "serviceAccount:${google_service_account.demo[each.value.account].email}"
}

resource "google_service_account_iam_member" "deployer_acts_as" {
  for_each = local.act_as

  service_account_id = google_service_account.demo[each.value].name
  role               = "roles/iam.serviceAccountUser"
  member             = "serviceAccount:${google_service_account.demo["demo-deployer"].email}"
}
