'use client'

import { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { 
  Search, 
  Filter, 
  Download, 
  Eye, 
  Calendar, 
  Clock, 
  CheckCircle, 
  AlertCircle, 
  Loader2,
  ExternalLink
} from 'lucide-react'
import { format } from 'date-fns'

interface VideoProcessing {
  id: string
  originalName: string
  caption: string
  backgroundUsed: number
  status: 'completed' | 'processing' | 'failed' | 'queued'
  createdAt: Date
  processedAt?: Date
  duration: number
  fileSize: number
  instagramUrl?: string
  hashtags: string[]
}

const mockData: VideoProcessing[] = [
  {
    id: '1',
    originalName: 'vacation_video.mp4',
    caption: 'Amazing sunset at the beach! 🌅',
    backgroundUsed: 0,
    status: 'completed',
    createdAt: new Date('2024-01-15T10:30:00'),
    processedAt: new Date('2024-01-15T10:32:15'),
    duration: 45,
    fileSize: 12.5,
    instagramUrl: 'https://instagram.com/p/abc123',
    hashtags: ['#sunset', '#beach', '#vacation', '#travel', '#nature']
  },
  {
    id: '2',
    originalName: 'cooking_demo.mp4',
    caption: 'Quick pasta recipe for busy weekdays',
    backgroundUsed: 1,
    status: 'processing',
    createdAt: new Date('2024-01-15T09:15:00'),
    duration: 58,
    fileSize: 25.8,
    hashtags: ['#cooking', '#recipe', '#pasta', '#food', '#quickmeals']
  },
  {
    id: '3',
    originalName: 'workout_routine.mp4',
    caption: '10-minute morning workout to start your day right',
    backgroundUsed: 2,
    status: 'completed',
    createdAt: new Date('2024-01-14T07:00:00'),
    processedAt: new Date('2024-01-14T07:02:30'),
    duration: 60,
    fileSize: 18.3,
    instagramUrl: 'https://instagram.com/p/def456',
    hashtags: ['#workout', '#fitness', '#morning', '#health', '#exercise']
  },
  {
    id: '4',
    originalName: 'product_showcase.mp4',
    caption: 'Check out our latest product features',
    backgroundUsed: 0,
    status: 'failed',
    createdAt: new Date('2024-01-13T14:20:00'),
    duration: 35,
    fileSize: 8.7,
    hashtags: ['#product', '#tech', '#innovation', '#launch']
  }
]

export default function HistoryPage() {
  const [searchTerm, setSearchTerm] = useState('')
  const [statusFilter, setStatusFilter] = useState<string>('all')
  const [sortBy, setSortBy] = useState<'newest' | 'oldest' | 'name'>('newest')

  const filteredData = mockData
    .filter(item => {
      const matchesSearch = item.originalName.toLowerCase().includes(searchTerm.toLowerCase()) ||
                           item.caption.toLowerCase().includes(searchTerm.toLowerCase())
      const matchesStatus = statusFilter === 'all' || item.status === statusFilter
      return matchesSearch && matchesStatus
    })
    .sort((a, b) => {
      switch (sortBy) {
        case 'newest':
          return b.createdAt.getTime() - a.createdAt.getTime()
        case 'oldest':
          return a.createdAt.getTime() - b.createdAt.getTime()
        case 'name':
          return a.originalName.localeCompare(b.originalName)
        default:
          return 0
      }
    })

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-green-500" />
      case 'processing':
        return <Loader2 className="h-4 w-4 text-blue-500 animate-spin" />
      case 'failed':
        return <AlertCircle className="h-4 w-4 text-red-500" />
      case 'queued':
        return <Clock className="h-4 w-4 text-yellow-500" />
      default:
        return null
    }
  }

  const getStatusBadge = (status: string) => {
    const variants = {
      completed: 'default',
      processing: 'secondary',
      failed: 'destructive',
      queued: 'outline'
    } as const
    
    return (
      <Badge variant={variants[status as keyof typeof variants] || 'outline'}>
        {status.charAt(0).toUpperCase() + status.slice(1)}
      </Badge>
    )
  }

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const formatFileSize = (mb: number) => {
    return `${mb.toFixed(1)} MB`
  }

  const getBackgroundName = (index: number) => {
    return `Background ${index + 1}`
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Processing History</h1>
        <p className="text-muted-foreground">
          View and manage your video processing history
        </p>
      </div>

      {/* Filters and Search */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex flex-col sm:flex-row gap-4">
            <div className="flex-1">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                <Input
                  placeholder="Search videos..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            
            <div className="flex gap-2">
              <select 
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="px-3 py-2 border rounded-md text-sm"
              >
                <option value="all">All Status</option>
                <option value="completed">Completed</option>
                <option value="processing">Processing</option>
                <option value="failed">Failed</option>
                <option value="queued">Queued</option>
              </select>
              
              <select 
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value as any)}
                className="px-3 py-2 border rounded-md text-sm"
              >
                <option value="newest">Newest First</option>
                <option value="oldest">Oldest First</option>
                <option value="name">Name A-Z</option>
              </select>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Results */}
      <div className="space-y-4">
        {filteredData.length === 0 ? (
          <Card>
            <CardContent className="py-12 text-center">
              <p className="text-muted-foreground">No videos found matching your criteria.</p>
            </CardContent>
          </Card>
        ) : (
          filteredData.map((item) => (
            <Card key={item.id}>
              <CardContent className="pt-6">
                <div className="flex flex-col lg:flex-row lg:items-center gap-4">
                  {/* Video Info */}
                  <div className="flex-1 space-y-2">
                    <div className="flex items-center gap-2">
                      {getStatusIcon(item.status)}
                      <h3 className="font-semibold">{item.originalName}</h3>
                      {getStatusBadge(item.status)}
                    </div>
                    
                    <p className="text-sm text-muted-foreground line-clamp-2">
                      {item.caption}
                    </p>
                    
                    <div className="flex flex-wrap gap-1">
                      {item.hashtags.map((tag, index) => (
                        <span key={index} className="text-xs bg-muted px-2 py-1 rounded">
                          {tag}
                        </span>
                      ))}
                    </div>
                  </div>

                  {/* Metadata */}
                  <div className="text-sm text-muted-foreground space-y-1 lg:text-right">
                    <div className="flex items-center gap-1 lg:justify-end">
                      <Calendar className="h-3 w-3" />
                      <span>{format(item.createdAt, 'MMM d, yyyy HH:mm')}</span>
                    </div>
                    
                    {item.processedAt && (
                      <div className="flex items-center gap-1 lg:justify-end">
                        <CheckCircle className="h-3 w-3" />
                        <span>Processed {format(item.processedAt, 'HH:mm')}</span>
                      </div>
                    )}
                    
                    <div className="flex items-center gap-4 lg:justify-end">
                      <span>{formatDuration(item.duration)}</span>
                      <span>{formatFileSize(item.fileSize)}</span>
                      <span>{getBackgroundName(item.backgroundUsed)}</span>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex gap-2">
                    {item.status === 'completed' && item.instagramUrl && (
                      <Button variant="outline" size="sm" asChild>
                        <a href={item.instagramUrl} target="_blank" rel="noopener noreferrer">
                          <ExternalLink className="h-4 w-4" />
                        </a>
                      </Button>
                    )}
                    
                    <Button variant="outline" size="sm">
                      <Eye className="h-4 w-4" />
                    </Button>
                    
                    {item.status === 'completed' && (
                      <Button variant="outline" size="sm">
                        <Download className="h-4 w-4" />
                      </Button>
                    )}
                  </div>
                </div>
              </CardContent>
            </Card>
          ))
        )}
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="pt-6 text-center">
            <div className="text-2xl font-bold text-green-600">
              {mockData.filter(item => item.status === 'completed').length}
            </div>
            <div className="text-sm text-muted-foreground">Completed</div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="pt-6 text-center">
            <div className="text-2xl font-bold text-blue-600">
              {mockData.filter(item => item.status === 'processing').length}
            </div>
            <div className="text-sm text-muted-foreground">Processing</div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="pt-6 text-center">
            <div className="text-2xl font-bold text-red-600">
              {mockData.filter(item => item.status === 'failed').length}
            </div>
            <div className="text-sm text-muted-foreground">Failed</div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="pt-6 text-center">
            <div className="text-2xl font-bold">
              {mockData.length}
            </div>
            <div className="text-sm text-muted-foreground">Total</div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}