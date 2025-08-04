import { VideoUploader } from '@/components/VideoUploader'

export default function Home() {
  return (
    <div className="space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold tracking-tight text-foreground sm:text-6xl">
          Video Processor
        </h1>
        <p className="mt-6 text-lg leading-8 text-muted-foreground max-w-2xl mx-auto">
          Upload your videos and automatically process them with background overlays, 
          caption enhancements, and Instagram-ready formatting.
        </p>
      </div>

      <VideoUploader />
    </div>
  )
}