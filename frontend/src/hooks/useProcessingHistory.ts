import { useState, useEffect, useCallback } from 'react'
import { videoApi, ProcessingHistory } from '@/lib/api'
import toast from 'react-hot-toast'

interface UseProcessingHistoryReturn {
  videos: ProcessingHistory[]
  isLoading: boolean
  error: string | null
  totalCount: number
  currentPage: number
  totalPages: number
  refreshHistory: () => Promise<void>
  loadPage: (page: number) => Promise<void>
  deleteVideo: (videoId: string) => Promise<void>
}

export function useProcessingHistory(itemsPerPage = 10): UseProcessingHistoryReturn {
  const [videos, setVideos] = useState<ProcessingHistory[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [totalCount, setTotalCount] = useState(0)
  const [currentPage, setCurrentPage] = useState(1)

  const totalPages = Math.ceil(totalCount / itemsPerPage)

  const loadHistory = useCallback(async (page: number = 1) => {
    setIsLoading(true)
    setError(null)

    try {
      const response = await videoApi.getHistory(page, itemsPerPage)
      setVideos(response.videos)
      setTotalCount(response.total)
      setCurrentPage(page)
    } catch (error: any) {
      console.error('Error loading history:', error)
      setError(error.response?.data?.message || 'Failed to load processing history')
      toast.error('Failed to load processing history')
    } finally {
      setIsLoading(false)
    }
  }, [itemsPerPage])

  const refreshHistory = useCallback(async () => {
    await loadHistory(currentPage)
  }, [loadHistory, currentPage])

  const loadPage = useCallback(async (page: number) => {
    await loadHistory(page)
  }, [loadHistory])

  const deleteVideo = useCallback(async (videoId: string) => {
    try {
      await videoApi.deleteVideo(videoId)
      toast.success('Video deleted successfully')
      
      // Remove from local state
      setVideos(prev => prev.filter(video => video.id !== videoId))
      setTotalCount(prev => prev - 1)
      
      // If current page becomes empty, go to previous page
      if (videos.length === 1 && currentPage > 1) {
        await loadPage(currentPage - 1)
      }
    } catch (error: any) {
      console.error('Error deleting video:', error)
      toast.error(error.response?.data?.message || 'Failed to delete video')
    }
  }, [videos.length, currentPage, loadPage])

  // Load initial data
  useEffect(() => {
    loadHistory(1)
  }, [loadHistory])

  return {
    videos,
    isLoading,
    error,
    totalCount,
    currentPage,
    totalPages,
    refreshHistory,
    loadPage,
    deleteVideo,
  }
}