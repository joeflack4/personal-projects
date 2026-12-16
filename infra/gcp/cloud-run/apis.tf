resource "google_project_service" "enabled" {
  for_each = local.services

  service = each.value
  # Removing a line here, or destroying, never switches a Google service off.
  disable_on_destroy = false
}
