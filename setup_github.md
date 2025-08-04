# 🔗 GitHub Repository Setup Guide

Follow these steps to connect your project to GitHub and set up automated deployment.

## 📁 Step 1: Create GitHub Repository

1. **Go to GitHub** and create a new repository:
   - Repository name: `telegram-instagram-processor` (or your preferred name)
   - Description: `Automated Telegram to Instagram video processor with AI-powered hashtags`
   - Set to Public or Private (your choice)
   - **Don't** initialize with README, .gitignore, or license (we already have these)

2. **Copy the repository URL** (you'll need it in Step 3)

## 🔧 Step 2: Configure Local Git Repository

Run these commands in your project directory:

```bash
# Configure Git (if not already done globally)
git config user.name "Your Name"
git config user.email "your.email@example.com"

# Add all files to Git
git add .

# Create initial commit
git commit -m "feat: initial commit - complete Telegram to Instagram video processor

- FastAPI microservice with async processing
- Telegram webhook integration
- FFmpeg video processing with background overlay
- Gemini AI hashtag generation and caption enhancement
- Instagram Graph API integration
- Google Drive storage for videos and backgrounds
- Docker containerization and GCP Cloud Run deployment
- Comprehensive error handling and monitoring
- Production-ready configuration and secrets management"
```

## 🌐 Step 3: Connect to GitHub

```bash
# Add GitHub remote (replace with your repository URL)
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY_NAME.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## 🔐 Step 4: Set up GitHub Secrets (for CI/CD)

Go to your GitHub repository → Settings → Secrets and variables → Actions

Add these secrets for automated deployment:

### Required Secrets:
1. **`GCP_PROJECT_ID`**: Your Google Cloud Project ID
2. **`GCP_SERVICE_ACCOUNT_KEY`**: Your service account JSON key (entire content)

### To get the service account key:
```bash
# Create service account for GitHub Actions
gcloud iam service-accounts create github-actions \
    --display-name="GitHub Actions Deployment"

# Grant necessary permissions
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:github-actions@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/run.admin"

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:github-actions@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/storage.admin"

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:github-actions@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/iam.serviceAccountUser"

# Create and download key
gcloud iam service-accounts keys create github-actions-key.json \
    --iam-account=github-actions@YOUR_PROJECT_ID.iam.gserviceaccount.com

# Copy the content of github-actions-key.json and paste as GCP_SERVICE_ACCOUNT_KEY secret
```

## 🚀 Step 5: Test GitHub Actions

1. **Push a change** to trigger the workflow:
```bash
# Make a small change
echo "# GitHub Actions Enabled" >> README.md
git add README.md
git commit -m "docs: enable GitHub Actions deployment"
git push origin main
```

2. **Check the Actions tab** in your GitHub repository to see the deployment progress

## 📊 Step 6: Repository Settings

### Branch Protection (Recommended)
1. Go to Settings → Branches
2. Add rule for `main` branch:
   - Require pull request reviews
   - Require status checks to pass
   - Include administrators

### Repository Topics
Add these topics to help others discover your project:
- `telegram-bot`
- `instagram-api`
- `video-processing`
- `fastapi`
- `docker`
- `google-cloud`
- `ffmpeg`
- `ai-hashtags`
- `gemini-ai`
- `automation`

## 🔗 Step 7: Update Cloud Build (Optional)

If you want to use Google Cloud Build instead of GitHub Actions:

1. **Connect repository to Cloud Build**:
```bash
# Install Cloud Build GitHub app
# Go to: https://github.com/marketplace/google-cloud-build

# Create trigger
gcloud builds triggers create github \
    --repo-name=YOUR_REPOSITORY_NAME \
    --repo-owner=YOUR_USERNAME \
    --branch-pattern="^main$" \
    --build-config=cloudbuild.yaml
```

## 📝 Step 8: Update Documentation

Update the repository URL in your documentation:

1. **Update cloudbuild.yaml** (line with PROJECT_ID):
```yaml
# Replace PROJECT_ID with your actual project ID
```

2. **Update README.md** with your repository URL:
```markdown
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY_NAME.git
```

## 🎯 Step 9: Create Your First Release

1. **Tag a release**:
```bash
git tag -a v1.0.0 -m "Release v1.0.0: Complete Telegram to Instagram processor"
git push origin v1.0.0
```

2. **Create GitHub Release**:
   - Go to Releases → Create a new release
   - Choose the v1.0.0 tag
   - Add release notes with features and setup instructions

## ✅ Verification Checklist

- [ ] Repository created on GitHub
- [ ] Local repository connected to GitHub
- [ ] All files pushed successfully
- [ ] GitHub Actions secrets configured
- [ ] Deployment workflow working
- [ ] Branch protection enabled (optional)
- [ ] Repository topics added
- [ ] Documentation updated with correct URLs
- [ ] First release created

## 🔧 Troubleshooting

### Common Issues:

1. **Authentication Failed**:
```bash
# Use personal access token instead of password
git remote set-url origin https://USERNAME:TOKEN@github.com/USERNAME/REPO.git
```

2. **Large files rejected**:
```bash
# Remove large files from Git history if needed
git filter-branch --force --index-filter 'git rm --cached --ignore-unmatch large-file.ext' --prune-empty --tag-name-filter cat -- --all
```

3. **GitHub Actions failing**:
   - Check that all secrets are properly set
   - Verify service account permissions
   - Check the Actions logs for specific errors

## 🎉 Next Steps

After connecting to GitHub:

1. **Set up monitoring** for your deployed service
2. **Configure Telegram webhook** to point to your deployed URL
3. **Test the complete workflow** with a real video
4. **Share your project** with the community
5. **Consider contributing improvements** back to the open source community

Your Telegram to Instagram Video Processor is now ready for collaborative development and automated deployment! 🚀