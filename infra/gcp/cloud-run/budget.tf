# Optional alert-only budget for the whole project (emails billing admins at 50%, 90% and 100%).
# Needs the Billing Budgets API and permission on the billing account.
resource "google_project_service" "billing_budgets" {
  count = var.create_alert_budget ? 1 : 0

  service            = "billingbudgets.googleapis.com"
  disable_on_destroy = false
}

resource "google_billing_budget" "project_alert" {
  count = var.create_alert_budget ? 1 : 0

  billing_account = var.billing_account_id
  display_name    = "portfolio-demos: whole project (alert only)"

  budget_filter {
    projects = ["projects/${var.project_number}"]
  }

  amount {
    specified_amount {
      currency_code = "USD"
      units         = tostring(var.alert_budget_usd)
    }
  }

  threshold_rules {
    threshold_percent = 0.5
  }
  threshold_rules {
    threshold_percent = 0.9
  }
  threshold_rules {
    threshold_percent = 1.0
  }

  depends_on = [google_project_service.billing_budgets]

  lifecycle {
    precondition {
      condition     = var.billing_account_id != ""
      error_message = "Set billing_account_id to create the alert budget."
    }
  }
}
