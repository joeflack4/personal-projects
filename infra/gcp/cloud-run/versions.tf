terraform {
  # 1.7+ for import blocks with for_each. OpenTofu 1.7+ works too.
  required_version = ">= 1.7"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 6.10, < 8.0"
    }
  }

  # State lives in a private, versioned Cloud Storage bucket, never in Git.
  # The bucket name is passed at init time: terraform init -backend-config=backend.hcl
  backend "gcs" {
    prefix = "portfolio-demos"
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}
