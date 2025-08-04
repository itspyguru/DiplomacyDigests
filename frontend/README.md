# Video Processor Frontend

A beautiful Next.js frontend for processing videos with automated background overlays and Instagram publishing.

## Features

### 🎬 Video Upload & Processing
- **Drag & Drop Interface**: Intuitive video upload with drag-and-drop support
- **Real-time Preview**: Preview videos before processing
- **Processing Status**: Real-time progress tracking with WebSocket updates
- **Background Overlays**: Choose from 3 rotating background images
- **Caption Editor**: Rich text input with hashtag generation

### 📱 Instagram Integration
- **Auto-posting**: Automatically publish processed videos to Instagram
- **Hashtag Generation**: AI-powered hashtag suggestions
- **Connection Status**: Visual Instagram connection indicators
- **Publishing Controls**: Manual or automatic posting options

### 📊 Dashboard & History
- **Processing History**: View all uploaded and processed videos
- **Status Tracking**: Monitor processing stages (uploading, processing, complete)
- **Search & Filter**: Find videos by name, status, or date
- **Analytics**: Processing statistics and success rates

### ⚙️ Settings & Configuration
- **Background Management**: Upload and manage background images
- **Instagram Settings**: Configure API credentials and posting preferences
- **Processing Options**: Quality settings and file size limits
- **Notification Settings**: Email notifications for completed processing

## Tech Stack

- **Framework**: Next.js 14 with App Router
- **Styling**: Tailwind CSS + shadcn/ui components
- **State Management**: React hooks + Zustand (for complex state)
- **API Integration**: Axios with custom hooks
- **Real-time Updates**: WebSocket connections
- **Notifications**: React Hot Toast
- **Forms**: React Hook Form
- **Date Handling**: date-fns
- **Icons**: Lucide React

## Getting Started

### Prerequisites
- Node.js 18+ 
- npm or yarn
- Backend API running (see backend documentation)

### Installation

1. **Install dependencies**:
   ```bash
   npm install
   ```

2. **Configure environment variables**:
   ```bash
   cp .env.example .env.local
   ```
   
   Update `.env.local` with your API URL:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

3. **Start development server**:
   ```bash
   npm run dev
   ```

4. **Open your browser**:
   Visit [http://localhost:3000](http://localhost:3000)

## Project Structure

```
src/
├── app/                    # Next.js app router pages
│   ├── globals.css        # Global styles with CSS variables
│   ├── layout.tsx         # Root layout with navigation
│   ├── page.tsx           # Home page with video uploader
│   ├── history/           # Processing history page
│   └── settings/          # Settings configuration page
├── components/            # React components
│   ├── ui/               # shadcn/ui base components
│   ├── Navbar.tsx        # Navigation component
│   └── VideoUploader.tsx # Main upload interface
├── hooks/                # Custom React hooks
│   ├── useVideoUpload.ts # Video upload & processing
│   ├── useProcessingHistory.ts # History management
│   └── useSettings.ts    # Settings management
├── lib/                  # Utility libraries
│   ├── api.ts           # API client and endpoints
│   └── utils.ts         # General utilities
└── types/               # TypeScript type definitions
```

## API Integration

The frontend communicates with the backend through:

- **REST API**: Main CRUD operations
- **WebSocket**: Real-time processing updates
- **File Upload**: Multipart form data for video uploads

### Key API Endpoints

- `POST /api/videos/upload` - Upload video files
- `POST /api/videos/{id}/process` - Start video processing
- `GET /api/videos/history` - Get processing history
- `GET /api/settings` - Get configuration settings
- `WS /ws/videos/{id}` - Real-time processing updates

## Development

### Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint
- `npm run type-check` - Run TypeScript checks

### Component Development

Components follow these patterns:

1. **UI Components**: Base components in `components/ui/`
2. **Feature Components**: Business logic components in `components/`
3. **Custom Hooks**: Reusable logic in `hooks/`
4. **API Layer**: Centralized API calls in `lib/api.ts`

### Styling Guidelines

- Use Tailwind CSS utility classes
- Follow shadcn/ui design system
- Responsive design with mobile-first approach
- Dark mode support through CSS variables

## Environment Variables

```env
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000

# Optional: Analytics
NEXT_PUBLIC_GA_ID=your-ga-id

# Optional: Error Tracking
NEXT_PUBLIC_SENTRY_DSN=your-sentry-dsn
```

## Deployment

### Vercel (Recommended)
1. Connect your GitHub repository to Vercel
2. Configure environment variables
3. Deploy automatically on push

### Docker
```bash
# Build image
docker build -t video-processor-frontend .

# Run container
docker run -p 3000:3000 video-processor-frontend
```

### Manual Build
```bash
npm run build
npm run start
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - see LICENSE file for details