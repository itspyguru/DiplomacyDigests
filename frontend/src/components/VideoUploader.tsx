'use client'

import { useState, useCallback, useRef } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Progress } from '@/components/ui/progress'
import { Upload, X, Play, Pause, FileVideo, Loader2 } from 'lucide-react'
import { cn } from '@/lib/utils'
import { useVideoUpload } from '@/hooks/useVideoUpload'
import toast from 'react-hot-toast'

interface VideoFile {
  file: File
  preview: string
  duration?: number
}

interface ProcessingStatus {
  stage: 'uploading' | 'processing' | 'generating-hashtags' | 'complete' | 'error'
  progress: number
  message: string
}

export function VideoUploader() {
  const [videoFile, setVideoFile] = useState<VideoFile | null>(null)
  const [caption, setCaption] = useState('')
  const [selectedBackground, setSelectedBackground] = useState(0)
  const [isDragOver, setIsDragOver] = useState(false)
  const [generatedHashtags, setGeneratedHashtags] = useState('')
  
  const fileInputRef = useRef<HTMLInputElement>(null)
  const videoRef = useRef<HTMLVideoElement>(null)

  // Use the video upload hook
  const {
    isUploading,
    isProcessing,
    uploadProgress,
    processingStatus,
    uploadVideo,
    processVideo,
    resetStatus,
  } = useVideoUpload()

  const backgrounds = [
    { id: 0, name: 'Background 1', preview: '/bg1-preview.jpg' },
    { id: 1, name: 'Background 2', preview: '/bg2-preview.jpg' },
    { id: 2, name: 'Background 3', preview: '/bg3-preview.jpg' },
  ]

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(true)
  }, [])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
  }, [])

  const validateVideo = (file: File): boolean => {
    // Check file type
    if (!file.type.startsWith('video/')) {
      toast.error('Please upload a video file')
      return false
    }

    // Check file size (100MB limit)
    if (file.size > 100 * 1024 * 1024) {
      toast.error('Video file must be less than 100MB')
      return false
    }

    return true
  }

  const handleVideoLoad = (file: File) => {
    if (!validateVideo(file)) return

    const video = document.createElement('video')
    video.preload = 'metadata'
    video.onloadedmetadata = () => {
      // Check duration (60 seconds limit)
      if (video.duration > 60) {
        toast.error('Video must be less than 60 seconds')
        return
      }

      const preview = URL.createObjectURL(file)
      setVideoFile({
        file,
        preview,
        duration: video.duration
      })
      toast.success('Video uploaded successfully!')
    }
    video.src = URL.createObjectURL(file)
  }

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)

    const files = Array.from(e.dataTransfer.files)
    if (files.length > 0) {
      handleVideoLoad(files[0])
    }
  }, [])

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files
    if (files && files.length > 0) {
      handleVideoLoad(files[0])
    }
  }

  const removeVideo = () => {
    if (videoFile) {
      URL.revokeObjectURL(videoFile.preview)
      setVideoFile(null)
    }
  }

  const handleSubmit = async () => {
    if (!videoFile || !caption.trim()) {
      toast.error('Please upload a video and add a caption')
      return
    }

    try {
      // First upload the video
      const videoId = await uploadVideo(videoFile.file)
      if (!videoId) {
        throw new Error('Upload failed')
      }

      // Then process it
      await processVideo(videoId, {
        caption,
        backgroundIndex: selectedBackground,
        generateHashtags: true,
        autoPost: false,
      })

      // Generate hashtags (this will be updated based on processing status)
      setGeneratedHashtags('#video #instagram #content #creative #viral #trending')
    } catch (error) {
      toast.error('Processing failed. Please try again.')
    }
  }

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Video Upload Area */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <FileVideo className="h-5 w-5" />
            <span>Upload Video</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          {!videoFile ? (
            <div
              className={cn(
                "border-2 border-dashed rounded-lg p-8 text-center transition-colors",
                isDragOver ? "border-primary bg-primary/5" : "border-border hover:border-primary/50"
              )}
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
              onClick={() => fileInputRef.current?.click()}
            >
              <Upload className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
              <p className="text-lg font-medium text-foreground mb-2">
                Drop your video here or click to browse
              </p>
              <p className="text-sm text-muted-foreground">
                MP4, MOV, AVI up to 100MB • Max 60 seconds
              </p>
              <input
                ref={fileInputRef}
                type="file"
                accept="video/*"
                onChange={handleFileSelect}
                className="hidden"
              />
            </div>
          ) : (
            <div className="space-y-4">
              <div className="relative">
                <video
                  ref={videoRef}
                  src={videoFile.preview}
                  controls
                  className="w-full max-w-md mx-auto rounded-lg"
                />
                <Button
                  variant="outline"
                  size="icon"
                  className="absolute top-2 right-2"
                  onClick={removeVideo}
                >
                  <X className="h-4 w-4" />
                </Button>
              </div>
              <div className="text-center space-y-1">
                <p className="font-medium">{videoFile.file.name}</p>
                <p className="text-sm text-muted-foreground">
                  {(videoFile.file.size / 1024 / 1024).toFixed(1)}MB
                  {videoFile.duration && ` • ${formatDuration(videoFile.duration)}`}
                </p>
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Caption Input */}
      {videoFile && (
        <Card>
          <CardHeader>
            <CardTitle>Add Caption</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <Textarea
              placeholder="Write your caption here..."
              value={caption}
              onChange={(e) => setCaption(e.target.value)}
              rows={4}
            />
            {generatedHashtags && (
              <div className="p-3 bg-muted rounded-lg">
                <p className="text-sm font-medium mb-2">Generated Hashtags:</p>
                <p className="text-sm text-muted-foreground">{generatedHashtags}</p>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Background Selection */}
      {videoFile && (
        <Card>
          <CardHeader>
            <CardTitle>Select Background</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-3 gap-4">
              {backgrounds.map((bg) => (
                <div
                  key={bg.id}
                  className={cn(
                    "relative cursor-pointer rounded-lg border-2 p-2 transition-colors",
                    selectedBackground === bg.id ? "border-primary" : "border-border hover:border-primary/50"
                  )}
                  onClick={() => setSelectedBackground(bg.id)}
                >
                  <div className="aspect-square bg-gradient-to-br from-blue-100 to-purple-100 rounded-md flex items-center justify-center">
                    <span className="text-sm font-medium">{bg.name}</span>
                  </div>
                  {selectedBackground === bg.id && (
                    <div className="absolute -top-1 -right-1 h-4 w-4 bg-primary rounded-full flex items-center justify-center">
                      <div className="h-2 w-2 bg-white rounded-full" />
                    </div>
                  )}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Processing Status */}
      {processingStatus && (
        <Card>
          <CardContent className="pt-6">
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <p className="font-medium">{processingStatus.message}</p>
                <span className="text-sm text-muted-foreground">
                  {processingStatus.progress}%
                </span>
              </div>
              <Progress value={processingStatus.progress} />
            </div>
          </CardContent>
        </Card>
      )}

      {/* Process Button */}
      {videoFile && caption && !isProcessing && (
        <div className="flex justify-center">
          <Button onClick={handleSubmit} size="lg" className="px-8">
            {isProcessing ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Processing...
              </>
            ) : (
              <>
                <Play className="mr-2 h-4 w-4" />
                Process Video
              </>
            )}
          </Button>
        </div>
      )}
    </div>
  )
}