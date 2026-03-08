#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# Cloud Run Deployment — CNCF Buildpacks (no Dockerfile required)
#
# Deploys the FastAPI backend to Google Cloud Run using --source mode,
# which auto-detects the Python runtime via Buildpacks.
#
# Prerequisites:
#   gcloud auth login
#   gcloud config set project <YOUR_PROJECT_ID>
#
# Usage:
#   chmod +x deploy_backend.sh
#   ./deploy_backend.sh
# ---------------------------------------------------------------------------

set -euo pipefail

SERVICE_NAME="arvi-companion-backend"
REGION="us-central1"
PORT="8000"

echo "🚀 [Deploy]: Building and deploying ${SERVICE_NAME} to Cloud Run (${REGION})..."
echo "📦 [Deploy]: Using CNCF Buildpacks (--source) — no Dockerfile needed"

gcloud run deploy "${SERVICE_NAME}" \
  --source ./backend \
  --region "${REGION}" \
  --port "${PORT}" \
  --allow-unauthenticated \
  --set-env-vars "\
GOOGLE_API_KEY=<YOUR_GOOGLE_API_KEY>,\
Maps_API_KEY=<YOUR_MAPS_API_KEY>,\
DEMO_MODE=false" \
  --memory 512Mi \
  --timeout 300 \
  --max-instances 3

echo ""
echo "✅ [Deploy]: ${SERVICE_NAME} deployed successfully!"
echo "🌐 [Deploy]: Run 'gcloud run services describe ${SERVICE_NAME} --region ${REGION} --format=\"value(status.url)\"' to get the live URL"
