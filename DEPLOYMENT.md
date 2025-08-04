# 🚀 Deployment Guide

Complete guide for deploying the Telegram to Instagram Video Processor on Google Cloud Platform.

## 📋 Prerequisites Checklist

### Telegram Setup
- [ ] Create Telegram bot via [@BotFather](https://t.me/botfather)
- [ ] Get bot token (format: `123456789:ABCDEF...`)
- [ ] Optionally set webhook secret for security

### Instagram Setup
- [ ] Instagram Business Account
- [ ] Facebook App with Instagram Basic Display API
- [ ] Long-lived Instagram Access Token
- [ ] Instagram User ID (numeric)

### Google Cloud Setup
- [ ] Google Cloud Project created
- [ ] Billing enabled
- [ ] Service Account with appropriate permissions
- [ ] Service Account JSON key downloaded

### Gemini AI Setup
- [ ] Google AI Studio account
- [ ] Gemini API key generated

## 🔧 Step-by-Step Deployment

### 1. Prepare Google Cloud Environment

```bash
# Set your project ID
export PROJECT_ID="your-project-id"
export REGION="us-central1"

# Set the project
gcloud config set project $PROJECT_ID

# Enable required APIs
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable secretmanager.googleapis.com
gcloud services enable drive.googleapis.com
```

### 2. Create Google Drive Setup

1. **Create a Google Drive folder** for video storage:
   - Go to [Google Drive](https://drive.google.com)
   - Create a new folder (e.g., "instagram-videos")
   - Get the folder ID from the URL: `https://drive.google.com/drive/folders/FOLDER_ID_HERE`

2. **Upload background images**:
   - Create three background images: `bg1.jpg`, `bg2.jpg`, `bg3.jpg`
   - Upload them to your Drive folder
   - These will be used for video overlays in rotation

3. **Set folder permissions**:
   - Right-click folder → Share
   - Add your service account email
   - Give "Editor" permissions

### 3. Configure Service Account

1. **Create Service Account**:
```bash
gcloud iam service-accounts create telegram-instagram-processor \
    --display-name="Telegram Instagram Processor"
```

2. **Grant necessary permissions**:
```bash
# Drive API access
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:telegram-instagram-processor@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/drive.file"

# Secret Manager access
gcloud secrets add-iam-policy-binding telegram-bot-token \
    --member="serviceAccount:telegram-instagram-processor@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/secretmanager.secretAccessor"
```

3. **Download Service Account Key**:
```bash
gcloud iam service-accounts keys create service-account.json \
    --iam-account=telegram-instagram-processor@$PROJECT_ID.iam.gserviceaccount.com
```

### 4. Set Up Secrets

Run the automated secrets setup script:

```bash
./scripts/setup_gcp_secrets.sh $PROJECT_ID $REGION
```

Or create secrets manually:

```bash
# Telegram Bot Token
echo -n "YOUR_TELEGRAM_BOT_TOKEN" | gcloud secrets create telegram-bot-token --data-file=-

# Instagram credentials
echo -n "YOUR_INSTAGRAM_ACCESS_TOKEN" | gcloud secrets create instagram-access-token --data-file=-
echo -n "YOUR_INSTAGRAM_USER_ID" | gcloud secrets create instagram-user-id --data-file=-

# Gemini API Key
echo -n "YOUR_GEMINI_API_KEY" | gcloud secrets create gemini-api-key --data-file=-

# Google Drive Folder ID
echo -n "YOUR_DRIVE_FOLDER_ID" | gcloud secrets create google-drive-folder-id --data-file=-

# Service Account JSON
gcloud secrets create google-service-account --data-file=service-account.json
```

### 5. Deploy Application

1. **Update cloudbuild.yaml** with your project ID:
```yaml
# Replace PROJECT_ID in cloudbuild.yaml
sed -i "s/PROJECT_ID/$PROJECT_ID/g" cloudbuild.yaml
```

2. **Update cloudrun-service.yaml** with your project ID:
```yaml
sed -i "s/PROJECT_ID/$PROJECT_ID/g" cloudrun-service.yaml
```

3. **Build and Deploy**:
```bash
gcloud builds submit --config cloudbuild.yaml
```

4. **Apply Cloud Run service configuration**:
```bash
gcloud run services replace cloudrun-service.yaml --region=$REGION
```

### 6. Get Service URL

```bash
SERVICE_URL=$(gcloud run services describe telegram-instagram-processor \
    --region=$REGION --format="value(status.url)")
echo "Service URL: $SERVICE_URL"
```

### 7. Configure Telegram Webhook

```bash
curl -X POST "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/setWebhook" \
     -H "Content-Type: application/json" \
     -d "{\"url\": \"$SERVICE_URL/api/v1/telegram/webhook\"}"
```

### 8. Test Deployment

1. **Health Check**:
```bash
curl $SERVICE_URL/health/
curl $SERVICE_URL/health/readiness
```

2. **Send test video** to your Telegram bot

3. **Check logs**:
```bash
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=telegram-instagram-processor" --limit=50
```

## 🔍 Verification Steps

### 1. Service Health
```bash
# Basic health
curl https://your-service-url.run.app/health/

# Detailed readiness
curl https://your-service-url.run.app/health/readiness
```

### 2. Webhook Status
```bash
curl "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/getWebhookInfo"
```

### 3. Instagram Connection
Send a test message to verify Instagram posting works.

## 🛠️ Configuration Options

### Cloud Run Service Configuration

Adjust resources in `cloudrun-service.yaml`:

```yaml
resources:
  limits:
    cpu: "2000m"      # 2 vCPUs
    memory: "4Gi"     # 4GB RAM
  requests:
    cpu: "500m"       # 0.5 vCPU minimum
    memory: "1Gi"     # 1GB RAM minimum
```

### Scaling Configuration

```yaml
metadata:
  annotations:
    autoscaling.knative.dev/maxScale: "10"  # Max instances
    autoscaling.knative.dev/minScale: "0"   # Min instances (0 = scale to zero)
```

### Timeout Configuration

```yaml
spec:
  template:
    spec:
      timeoutSeconds: 3600  # 1 hour timeout for video processing
```

## 🔒 Security Best Practices

### 1. Webhook Security
Add webhook secret for additional security:
```bash
# Create webhook secret
openssl rand -hex 32 > webhook_secret.txt
gcloud secrets create telegram-webhook-secret --data-file=webhook_secret.txt

# Update Telegram webhook with secret
curl -X POST "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/setWebhook" \
     -H "Content-Type: application/json" \
     -d "{\"url\": \"$SERVICE_URL/api/v1/telegram/webhook\", \"secret_token\": \"$(cat webhook_secret.txt)\"}"
```

### 2. Access Control
```bash
# Make service require authentication (if needed)
gcloud run services add-iam-policy-binding telegram-instagram-processor \
    --member="allUsers" \
    --role="roles/run.invoker" \
    --region=$REGION
```

### 3. Network Security
Configure VPC connector if needed for private network access.

## 📊 Monitoring Setup

### 1. Enable Logging
Logs are automatically sent to Cloud Logging. View them:
```bash
gcloud logging read "resource.type=cloud_run_revision" --limit=100
```

### 2. Set Up Alerts
Create alerts for errors and performance issues:
```bash
# Error rate alert
gcloud alpha monitoring policies create --policy-from-file=monitoring/error-rate-policy.yaml

# Memory usage alert  
gcloud alpha monitoring policies create --policy-from-file=monitoring/memory-policy.yaml
```

### 3. Custom Metrics
The application exports custom metrics for:
- Processing time per step
- Success/failure rates
- Video processing statistics

## 🔄 Updates and Rollbacks

### Deploy New Version
```bash
gcloud builds submit --config cloudbuild.yaml
```

### Rollback to Previous Version
```bash
# List revisions
gcloud run revisions list --service=telegram-instagram-processor --region=$REGION

# Rollback to specific revision
gcloud run services update-traffic telegram-instagram-processor \
    --to-revisions=telegram-instagram-processor-00001-abc=100 \
    --region=$REGION
```

## 🚨 Troubleshooting

### Common Deployment Issues

1. **Permission Denied**:
```bash
# Check service account permissions
gcloud projects get-iam-policy $PROJECT_ID
```

2. **Secret Access Issues**:
```bash
# Verify secret access
gcloud secrets versions access latest --secret="telegram-bot-token"
```

3. **Container Build Failures**:
```bash
# Check build logs
gcloud builds log $(gcloud builds list --limit=1 --format="value(id)")
```

4. **Service Not Starting**:
```bash
# Check service logs
gcloud run services logs read telegram-instagram-processor --region=$REGION
```

### Debug Commands

```bash
# Check service configuration
gcloud run services describe telegram-instagram-processor --region=$REGION

# Test container locally
docker run -p 8000:8000 --env-file .env gcr.io/$PROJECT_ID/telegram-instagram-processor

# Validate configuration
python scripts/validate_config.py
```

## 📈 Scaling Considerations

### High Traffic Setup
For high-volume usage:

1. **Increase instance limits**:
```yaml
autoscaling.knative.dev/maxScale: "50"
```

2. **Add more resources**:
```yaml
resources:
  limits:
    cpu: "4000m"
    memory: "8Gi"
```

3. **Use Cloud Storage** instead of Drive for better performance

4. **Implement queue system** for batch processing

### Cost Optimization

1. **Set minimum instances to 0** for cost savings
2. **Use preemptible instances** where possible
3. **Monitor and set resource limits**
4. **Implement cleanup jobs** for old files

## ✅ Post-Deployment Checklist

- [ ] Health checks passing
- [ ] Telegram webhook configured
- [ ] Test video processing works
- [ ] Instagram posting successful
- [ ] Logs are being generated
- [ ] Monitoring alerts configured
- [ ] Backup and recovery plan in place
- [ ] Documentation updated with URLs and credentials

---

🎉 **Congratulations! Your Telegram to Instagram Video Processor is now deployed and ready to use!**