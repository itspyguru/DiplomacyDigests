#!/bin/bash

# Setup script for creating Google Cloud secrets
# This script creates all necessary secrets for the Telegram to Instagram processor

set -e

PROJECT_ID=${1:-"your-project-id"}
REGION=${2:-"us-central1"}

echo "Setting up secrets for project: $PROJECT_ID in region: $REGION"

# Function to create secret if it doesn't exist
create_secret_if_not_exists() {
    local secret_name=$1
    local secret_value=$2
    
    if gcloud secrets describe $secret_name --project=$PROJECT_ID >/dev/null 2>&1; then
        echo "Secret $secret_name already exists, updating..."
        echo -n "$secret_value" | gcloud secrets versions add $secret_name --data-file=- --project=$PROJECT_ID
    else
        echo "Creating secret $secret_name..."
        echo -n "$secret_value" | gcloud secrets create $secret_name --data-file=- --project=$PROJECT_ID
    fi
}

# Check if gcloud is installed and authenticated
if ! command -v gcloud &> /dev/null; then
    echo "Error: gcloud CLI is not installed"
    exit 1
fi

# Check if user is authenticated
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | head -n 1 > /dev/null; then
    echo "Error: Not authenticated with gcloud. Run 'gcloud auth login' first"
    exit 1
fi

# Set the project
gcloud config set project $PROJECT_ID

echo "Please provide the following values (they will be stored as secrets):"

# Telegram Bot Token
read -s -p "Telegram Bot Token: " TELEGRAM_BOT_TOKEN
echo
create_secret_if_not_exists "telegram-bot-token" "$TELEGRAM_BOT_TOKEN"

# Telegram Webhook Secret (optional)
read -s -p "Telegram Webhook Secret (optional, press enter to skip): " TELEGRAM_WEBHOOK_SECRET
echo
if [ ! -z "$TELEGRAM_WEBHOOK_SECRET" ]; then
    create_secret_if_not_exists "telegram-webhook-secret" "$TELEGRAM_WEBHOOK_SECRET"
fi

# Instagram Access Token
read -s -p "Instagram Access Token: " INSTAGRAM_ACCESS_TOKEN
echo
create_secret_if_not_exists "instagram-access-token" "$INSTAGRAM_ACCESS_TOKEN"

# Instagram User ID
read -p "Instagram User ID: " INSTAGRAM_USER_ID
create_secret_if_not_exists "instagram-user-id" "$INSTAGRAM_USER_ID"

# Gemini API Key
read -s -p "Gemini API Key: " GEMINI_API_KEY
echo
create_secret_if_not_exists "gemini-api-key" "$GEMINI_API_KEY"

# Google Drive Folder ID
read -p "Google Drive Folder ID: " GOOGLE_DRIVE_FOLDER_ID
create_secret_if_not_exists "google-drive-folder-id" "$GOOGLE_DRIVE_FOLDER_ID"

# Google Service Account JSON
echo "Please provide the path to your Google Service Account JSON file:"
read -p "Service Account JSON file path: " SERVICE_ACCOUNT_PATH

if [ -f "$SERVICE_ACCOUNT_PATH" ]; then
    create_secret_if_not_exists "google-service-account" "$(cat $SERVICE_ACCOUNT_PATH)"
else
    echo "Error: Service account file not found at $SERVICE_ACCOUNT_PATH"
    exit 1
fi

echo ""
echo "✅ All secrets created successfully!"
echo ""
echo "Next steps:"
echo "1. Enable required APIs:"
echo "   gcloud services enable cloudbuild.googleapis.com"
echo "   gcloud services enable run.googleapis.com"
echo "   gcloud services enable secretmanager.googleapis.com"
echo ""
echo "2. Deploy the application:"
echo "   gcloud builds submit --config cloudbuild.yaml"
echo ""
echo "3. Set up Telegram webhook (replace YOUR_CLOUD_RUN_URL):"
echo "   curl -X POST \"https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/setWebhook\" \\"
echo "        -H \"Content-Type: application/json\" \\"
echo "        -d '{\"url\": \"YOUR_CLOUD_RUN_URL/api/v1/telegram/webhook\"}'"
echo ""

# Grant Cloud Run access to secrets
echo "Granting Cloud Run service account access to secrets..."

# Get the default compute service account
COMPUTE_SA="${PROJECT_ID}-compute@developer.gserviceaccount.com"

secrets=("telegram-bot-token" "instagram-access-token" "instagram-user-id" 
         "gemini-api-key" "google-drive-folder-id" "google-service-account")

if [ ! -z "$TELEGRAM_WEBHOOK_SECRET" ]; then
    secrets+=("telegram-webhook-secret")
fi

for secret in "${secrets[@]}"; do
    gcloud secrets add-iam-policy-binding $secret \
        --member="serviceAccount:$COMPUTE_SA" \
        --role="roles/secretmanager.secretAccessor" \
        --project=$PROJECT_ID
done

echo "✅ Secret permissions configured for Cloud Run!"