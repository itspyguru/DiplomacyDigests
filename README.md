# 🎬 Telegram to Instagram Video Processor

Automated system that processes videos sent via Telegram bot, overlays them on rotating background images, generates AI-powered hashtags using Gemini, and posts to Instagram.

## 🌟 Features

- **Telegram Bot Integration**: Receive videos via Telegram webhook
- **Video Processing**: FFmpeg-powered video overlay on rotating backgrounds  
- **AI-Powered Content**: Gemini-generated hashtags and caption enhancement
- **Instagram Publishing**: Automated posting to Instagram using Graph API
- **Google Drive Storage**: Public video hosting and background rotation state
- **Monitoring**: Comprehensive logging and performance metrics
- **Containerized**: Docker and Google Cloud Run ready

## 🏗️ Architecture

```
Telegram Bot → FastAPI Service → FFmpeg Processing → Google Drive → Instagram
                     ↓
              Gemini AI (Hashtags) → Background Rotation
```

## 🚀 Quick Start

### Prerequisites

1. **Telegram Bot**: Create via [@BotFather](https://t.me/botfather)
2. **Instagram Business Account**: With Graph API access
3. **Google Cloud Project**: With Drive API enabled
4. **Gemini API Key**: From Google AI Studio

### Local Development

1. **Clone and Setup**:
```bash
git clone <repository>
cd DiplomacyDigests
cp .env.example .env
```

2. **Configure Environment**:
Edit `.env` with your credentials:
```bash
TELEGRAM_BOT_TOKEN=your_bot_token
INSTAGRAM_ACCESS_TOKEN=your_instagram_token
INSTAGRAM_USER_ID=your_instagram_user_id
GOOGLE_APPLICATION_CREDENTIALS=./service-account.json
GOOGLE_DRIVE_FOLDER_ID=your_drive_folder_id
GEMINI_API_KEY=your_gemini_api_key
```

3. **Install Dependencies**:
```bash
pip install -r requirements.txt
```

4. **Validate Configuration**:
```bash
python scripts/validate_config.py
```

5. **Run Locally**:
```bash
python -m uvicorn app.main:app --reload
```

### Docker Deployment

```bash
# Build image
docker build -t telegram-instagram-processor .

# Run with docker-compose
docker-compose up -d
```

## ☁️ Google Cloud Platform Deployment

### 1. Enable Required APIs

```bash
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com  
gcloud services enable secretmanager.googleapis.com
gcloud services enable drive.googleapis.com
```

### 2. Setup Secrets

```bash
./scripts/setup_gcp_secrets.sh your-project-id us-central1
```

### 3. Deploy to Cloud Run

```bash
gcloud builds submit --config cloudbuild.yaml
```

### 4. Configure Telegram Webhook

```bash
curl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook" \
     -H "Content-Type: application/json" \
     -d '{"url": "https://your-service-url.run.app/api/v1/telegram/webhook"}'
```

## 📁 Project Structure

```
DiplomacyDigests/
├── app/
│   ├── core/           # Configuration and logging
│   ├── models/         # Pydantic data models
│   ├── routers/        # FastAPI route handlers
│   ├── services/       # Business logic services
│   └── utils/          # Utilities and helpers
├── backgrounds/        # Background images (bg1.jpg, bg2.jpg, bg3.jpg)
├── scripts/           # Deployment and utility scripts
├── Dockerfile         # Container configuration
├── docker-compose.yml # Local development setup
├── cloudbuild.yaml    # GCP Cloud Build config
└── requirements.txt   # Python dependencies
```

## 🔧 Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `TELEGRAM_BOT_TOKEN` | ✅ | Bot token from @BotFather |
| `TELEGRAM_WEBHOOK_SECRET` | ❌ | Optional webhook security |
| `INSTAGRAM_ACCESS_TOKEN` | ✅ | Instagram Graph API token |
| `INSTAGRAM_USER_ID` | ✅ | Instagram business account ID |
| `GOOGLE_APPLICATION_CREDENTIALS` | ✅ | Service account JSON path |
| `GOOGLE_DRIVE_FOLDER_ID` | ✅ | Drive folder for storage |
| `GEMINI_API_KEY` | ✅ | Gemini AI API key |
| `DEBUG` | ❌ | Debug mode (default: false) |
| `PORT` | ❌ | Server port (default: 8000) |
| `MAX_VIDEO_SIZE_MB` | ❌ | Max video size (default: 100) |
| `MAX_VIDEO_DURATION_SECONDS` | ❌ | Max duration (default: 60) |

### Background Images Setup

1. Create 3 background images: `bg1.jpg`, `bg2.jpg`, `bg3.jpg`
2. Upload to your Google Drive folder
3. The system will automatically rotate through them

## 📊 Monitoring

### Health Checks

- `GET /health/` - Basic health check
- `GET /health/readiness` - Detailed service status

### Logging

Logs include:
- Request/response details
- Processing pipeline metrics
- Error context and stack traces
- Performance monitoring
- User activity tracking

### Metrics

The system tracks:
- Processing time per pipeline step
- Memory and CPU usage
- File sizes and video metadata
- Success/failure rates

## 🔒 Security

- Environment variables for sensitive data
- Google Cloud Secret Manager integration
- Non-root container user
- Input validation and sanitization
- Secure temporary file handling
- Rate limiting and timeout protection

## 🚨 Troubleshooting

### Common Issues

1. **"Video too large"**: Reduce video size or increase `MAX_VIDEO_SIZE_MB`
2. **"FFmpeg not found"**: Install FFmpeg or check `FFMPEG_PATH`
3. **"Instagram API error"**: Verify access token and user ID
4. **"Drive access denied"**: Check service account permissions
5. **"Gemini quota exceeded"**: Monitor API usage and limits

### Debug Mode

Enable debug logging:
```bash
export DEBUG=true
python -m uvicorn app.main:app --reload
```

### Configuration Validation

```bash
python scripts/validate_config.py
```

## 📈 Performance Optimization

- **Parallel Processing**: AI tasks run concurrently
- **Efficient Cleanup**: Automatic temporary file removal
- **Memory Management**: Monitoring and limits
- **Async Operations**: Non-blocking I/O throughout
- **Resource Limits**: Configurable processing constraints

## 🔄 Workflow

1. User sends video to Telegram bot
2. Webhook triggers FastAPI endpoint
3. Video downloaded and validated
4. Next background image selected (rotation)
5. FFmpeg overlays video on background
6. Gemini generates hashtags and enhances caption
7. Processed video uploaded to Google Drive
8. Content posted to Instagram
9. User notified of success/failure
10. Cleanup and metrics logging

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and validation
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section
2. Review logs for error details
3. Validate configuration
4. Create an issue with full context

---

**Made with ❤️ for automated social media content creation**