# The project's ID and number are kept out of this public repo.
# Put them in terraform.tfvars (git-ignored); the values are stored as GitHub secrets
# TF_VAR_PROJECT_ID and TF_VAR_PROJECT_NUMBER.
variable "project_id" {
  description = "Google Cloud project that hosts the demos."
  type        = string
}

variable "project_number" {
  description = "Numeric project number. Part of every demo's address and of the workload identity provider's name."
  type        = string
}

variable "region" {
  description = "Region for Cloud Run and Artifact Registry."
  type        = string
  default     = "us-central1"
}

variable "github_owner_id" {
  description = "Numeric GitHub ID of the account whose repos may deploy (joeflack4). A number can't be taken over the way a name can."
  type        = string
  default     = "13045020"
}

variable "demos" {
  description = <<-EOT
    Cloud Run services, keyed by service name. GitHub Actions deploys the code;
    Terraform owns the service's shape (size, scaling, public access, identity).
    A new key creates the service with a placeholder image until its first deploy.
  EOT
  type = map(object({
    repo = string # GitHub repo that deploys it, for documentation and labels
    dir  = string # folder in that repo
  }))
  default = {
    "bch-growth-chart" = {
      repo = "job-hunt-demo-projects-bch-fullstack-js"
      dir  = "project-1-smart-growth-chart"
    }
    "bch-lab-feed" = {
      repo = "job-hunt-demo-projects-bch-fullstack-js"
      dir  = "project-2-hl7v2-lab-feed"
    }
  }

  validation {
    condition     = alltrue([for name in keys(var.demos) : can(regex("^[a-z][a-z0-9-]{0,48}$", name))])
    error_message = "Service names are lowercase letters, digits and hyphens, start with a letter, 49 characters at most."
  }
}

# Optional: a second, alert-only budget for the whole project.
# The existing spend-cap budget stays in the console (Terraform can't manage a spend cap).
variable "billing_account_id" {
  description = "Billing account ID (XXXXXX-XXXXXX-XXXXXX). Only needed when create_alert_budget is true."
  type        = string
  default     = ""
}

variable "create_alert_budget" {
  description = "Create an alert-only budget for the whole project. Off by default."
  type        = bool
  default     = false
}

variable "alert_budget_usd" {
  description = "Monthly amount for the alert-only budget, in US dollars."
  type        = number
  default     = 5
}
