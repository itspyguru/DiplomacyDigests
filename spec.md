# 📄 spec.md – Automated Telegram to Instagram Video Poster (n8n + GCP + FFmpeg)

## 🧠 Overview

This system allows automated Instagram posting via a Telegram bot using n8n and FFmpeg. The user sends a video with a caption to a Telegram bot. The system overlays the video on one of three background images (rotated cyclically), generates hashtags, and posts the processed video to Instagram.

---

## ⚙️ Stack

- **n8n** (Self-hosted on GCP VM)
- **Telegram Bot API**
- **Instagram Graph API**
- **FFmpeg** (Installed on GCP VM)
- **Python FastAPI microservice** (optional, for FFmpeg processing if not using `Execute Command`)
- **Cloudinary / GCS / S3** (for temporary public video hosting)
- **Persistent storage** (Google Sheet, Redis, or simple file for background rotation)

---

## 📥 Input

- **Video** (MP4, <60s) sent to Telegram bot
- **Caption** (accompanying message text)

---

## 📤 Output

- Instagram video post with:
  - Processed video (overlaid on background)
  - Original caption + generated hashtags

---

## 🧩 Workflow Breakdown

### 1. Telegram Bot → Webhook (n8n)
- **Trigger**: Telegram bot receives video message
- **n8n Webhook** captures:
  - Video binary
  - Caption text

### 2. Determine Next Background
- Cycle through 3 background images:
  - bg1.jpg, bg2.jpg, bg3.jpg
- Maintain index in:
  - Google Sheet
  - Redis
  - Or simple local file

### 3. Download Assets
- Video from Telegram file URL
- Background image from public URLs

### 4. Process with FFmpeg
- Command:
  ```bash
  ffmpeg -i background.jpg -i input.mp4 \
  -filter_complex "[1:v]scale=720:720[vid];[0:v][vid]overlay=(W-w)/2:(H-h)/2" \
  -c:a copy output.mp4
````

* Options:

  * Use `Execute Command` node in n8n
  * OR call external microservice via HTTP

### 5. Generate Hashtags

* Use a Function Node or OpenAI:

  * Extract keywords from caption
  * Format as hashtags

### 6. Upload Processed Video

* Upload final `output.mp4` to a publicly accessible location:

  * Cloudinary
  * Google Cloud Storage
  * Amazon S3

### 7. Post to Instagram

* Instagram Graph API:

  1. `POST /{ig-user-id}/media`

     * `video_url`
     * `caption` (caption + hashtags)
     * `access_token`
  2. `POST /{ig-user-id}/media_publish`

     * `creation_id`

---

## 🔒 Security

* Telegram Webhook endpoint secured with secret token or obfuscated path.
* Store Instagram tokens securely in n8n credentials.
* Use signed URLs or authenticated uploads for cloud storage.

---

## 🔁 Rotation Logic for Backgrounds

* Keep `last_used_bg_index` in:

  * Redis key (with TTL)
  * Google Sheet row
  * JSON file on disk
* Rotate: 0 → 1 → 2 → 0...

---

## ✅ Success Criteria

* Video posted on Instagram within 1 minute of Telegram submission.
* Correct background image overlay based on rotation.
* Hashtags generated and included in the caption.
* Errors logged and notified via Telegram or email.

---

## 🚀 Future Enhancements

* Video trimming for Instagram time limit
* Watermark or branding overlay
* Scheduled/delayed posting
* Support for carousel/multiple media
* Analytics dashboard (views, likes, etc.)

---

## 🗂 Folder Structure (GCP VM)

```bash
project-root/
├── backgrounds/
│   ├── bg1.jpg
│   ├── bg2.jpg
│   └── bg3.jpg
├── videos/
│   └── incoming/ & processed/
├── ffmpeg-worker/ (optional FastAPI app)
├── storage.json  (for index rotation)
├── n8n/ (docker-compose.yml if self-hosted)
```

---

## 📦 Deployment Checklist

* [ ] n8n installed and running on GCP VM
* [ ] FFmpeg installed and tested on GCP VM
* [ ] Telegram bot configured and webhook integrated
* [ ] Instagram Graph API access with required scopes
* [ ] Cloud storage bucket or Cloudinary set up
* [ ] Background images hosted and publicly accessible

```
