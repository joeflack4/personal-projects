#!/usr/bin/env bash
# One-time: creates the private, versioned bucket that holds Terraform's state.
# Run in Cloud Shell, signed in as the project owner. Safe to run again.
set -euo pipefail
PROJECT_ID="${PROJECT_ID:?Set PROJECT_ID first, e.g. PROJECT_ID=my-project bash $0}"
BUCKET="gs://${PROJECT_ID}-tfstate"

if ! gcloud storage buckets describe "$BUCKET" --project "$PROJECT_ID" >/dev/null 2>&1; then
  gcloud storage buckets create "$BUCKET" --project "$PROJECT_ID" --location us-central1 \
    --uniform-bucket-level-access --public-access-prevention
fi
gcloud storage buckets update "$BUCKET" --versioning
echo "State bucket ready: $BUCKET"
