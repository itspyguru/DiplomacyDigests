import { useState, useCallback } from 'react'
import { videoApi, VideoUploadResponse, VideoProcessingRequest, createWebSocketConnection } from '@/lib/api'
import toast from 'react-hot-toast'

interface UseVideoUploadReturn {
  isUploading: boolean
  isProcessing: boolean
  uploadProgress: number
  processingStatus: VideoUploadResponse | null
  uploadVideo: (file: File) => Promise<string | null>
  processVideo: (videoId: string, options: VideoProcessingRequest) => Promise<void>
  resetStatus: () => void
}

export function useVideoUpload(): UseVideoUploadReturn {
  const [isUploading, setIsUploading] = useState(false)
  const [isProcessing, setIsProcessing] = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [processingStatus, setProcessingStatus] = useState<VideoUploadResponse | null>(null)

  const uploadVideo = useCallback(async (file: File): Promise<string | null> => {
    setIsUploading(true)
    setUploadProgress(0)

    try {
      // Mock upload progress
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => {
          if (prev >= 90) {
            clearInterval(progressInterval)
            return prev
          }
          return prev + 10
        })
      }, 200)

      const response = await videoApi.uploadVideo(file)
      
      clearInterval(progressInterval)
      setUploadProgress(100)
      
      toast.success('Video uploaded successfully!')
      return response.id
    } catch (error: any) {
      console.error('Upload error:', error)
      toast.error(error.response?.data?.message || 'Upload failed')
      return null
    } finally {
      setIsUploading(false)
      setTimeout(() => setUploadProgress(0), 1000)
    }
  }, [])

  const processVideo = useCallback(async (videoId: string, options: VideoProcessingRequest) => {
    setIsProcessing(true)
    setProcessingStatus({
      id: videoId,
      status: 'processing',
      progress: 0,
      message: 'Starting video processing...'
    })

    try {
      // Start processing
      await videoApi.processVideo(videoId, options)

      // Create WebSocket connection for real-time updates
      const ws = createWebSocketConnection(videoId, (data) => {
        setProcessingStatus(data)
        
        if (data.status === 'completed') {
          toast.success('Video processed successfully!')
          setIsProcessing(false)
          ws.close()
        } else if (data.status === 'failed') {
          toast.error('Video processing failed')
          setIsProcessing(false)
          ws.close()
        }
      })

      // Fallback: poll for status updates if WebSocket fails
      const pollStatus = async () => {
        try {
          const status = await videoApi.getProcessingStatus(videoId)
          setProcessingStatus(status)
          
          if (status.status === 'completed' || status.status === 'failed') {
            setIsProcessing(false)
            if (status.status === 'completed') {
              toast.success('Video processed successfully!')
            } else {
              toast.error('Video processing failed')
            }
            return
          }
          
          // Continue polling
          setTimeout(pollStatus, 2000)
        } catch (error) {
          console.error('Status polling error:', error)
          setTimeout(pollStatus, 5000) // Retry with longer delay
        }
      }

      // Start polling as backup
      setTimeout(pollStatus, 5000)

    } catch (error: any) {
      console.error('Processing error:', error)
      toast.error(error.response?.data?.message || 'Processing failed')
      setIsProcessing(false)
      setProcessingStatus({
        id: videoId,
        status: 'failed',
        progress: 0,
        message: 'Processing failed'
      })
    }
  }, [])

  const resetStatus = useCallback(() => {
    setProcessingStatus(null)
    setIsProcessing(false)
    setIsUploading(false)
    setUploadProgress(0)
  }, [])

  return {
    isUploading,
    isProcessing,
    uploadProgress,
    processingStatus,
    uploadVideo,
    processVideo,
    resetStatus,
  }
}