'use client'

import { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Badge } from '@/components/ui/badge'
import { 
  Settings as SettingsIcon, 
  Upload, 
  Palette, 
  Hash, 
  Instagram, 
  Save,
  AlertCircle,
  CheckCircle,
  Camera
} from 'lucide-react'
import toast from 'react-hot-toast'

interface BackgroundImage {
  id: number
  name: string
  url: string
  isActive: boolean
}

export default function SettingsPage() {
  const [instagramSettings, setInstagramSettings] = useState({
    accessToken: '',
    userId: '',
    isConnected: false
  })

  const [hashtagSettings, setHashtagSettings] = useState({
    defaultHashtags: '#video #content #instagram',
    maxHashtags: 30,
    autoGenerate: true
  })

  const [backgroundImages, setBackgroundImages] = useState<BackgroundImage[]>([
    { id: 0, name: 'Background 1', url: '/bg1.jpg', isActive: true },
    { id: 1, name: 'Background 2', url: '/bg2.jpg', isActive: true },
    { id: 2, name: 'Background 3', url: '/bg3.jpg', isActive: true },
  ])

  const [processingSettings, setProcessingSettings] = useState({
    outputQuality: 'high',
    maxFileSize: 100,
    autoPost: false,
    notificationEmail: ''
  })

  const handleInstagramConnect = () => {
    // Simulate Instagram connection
    toast.success('Instagram connected successfully!')
    setInstagramSettings(prev => ({ ...prev, isConnected: true }))
  }

  const handleSaveSettings = () => {
    toast.success('Settings saved successfully!')
  }

  const handleBackgroundUpload = (index: number) => {
    // Simulate file upload
    toast.success(`Background ${index + 1} updated successfully!`)
  }

  const toggleBackground = (index: number) => {
    setBackgroundImages(prev =>
      prev.map(bg =>
        bg.id === index ? { ...bg, isActive: !bg.isActive } : bg
      )
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Settings</h1>
        <p className="text-muted-foreground">
          Configure your video processing and publishing preferences
        </p>
      </div>

      {/* Instagram Integration */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Instagram className="h-5 w-5" />
            <span>Instagram Integration</span>
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between p-4 border rounded-lg">
            <div className="flex items-center space-x-3">
              {instagramSettings.isConnected ? (
                <CheckCircle className="h-5 w-5 text-green-500" />
              ) : (
                <AlertCircle className="h-5 w-5 text-yellow-500" />
              )}
              <div>
                <p className="font-medium">
                  {instagramSettings.isConnected ? 'Connected' : 'Not Connected'}
                </p>
                <p className="text-sm text-muted-foreground">
                  {instagramSettings.isConnected 
                    ? 'Ready to publish videos to Instagram'
                    : 'Connect your Instagram account to enable auto-posting'
                  }
                </p>
              </div>
            </div>
            <Button 
              variant={instagramSettings.isConnected ? "outline" : "default"}
              onClick={handleInstagramConnect}
            >
              {instagramSettings.isConnected ? 'Reconnect' : 'Connect'}
            </Button>
          </div>

          {instagramSettings.isConnected && (
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label className="text-sm font-medium">User ID</label>
                <Input
                  value={instagramSettings.userId}
                  onChange={(e) => setInstagramSettings(prev => ({ ...prev, userId: e.target.value }))}
                  placeholder="Your Instagram User ID"
                />
              </div>
              <div>
                <label className="text-sm font-medium">Access Token</label>
                <Input
                  type="password"
                  value={instagramSettings.accessToken}
                  onChange={(e) => setInstagramSettings(prev => ({ ...prev, accessToken: e.target.value }))}
                  placeholder="Your Instagram Access Token"
                />
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Background Images */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Palette className="h-5 w-5" />
            <span>Background Images</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid gap-6 sm:grid-cols-3">
            {backgroundImages.map((bg) => (
              <div key={bg.id} className="space-y-3">
                <div className="relative">
                  <div className="aspect-square bg-gradient-to-br from-blue-100 to-purple-100 rounded-lg flex items-center justify-center border">
                    <Camera className="h-8 w-8 text-muted-foreground" />
                  </div>
                  <div className="absolute top-2 right-2">
                    <Badge variant={bg.isActive ? "default" : "secondary"}>
                      {bg.isActive ? "Active" : "Inactive"}
                    </Badge>
                  </div>
                </div>
                
                <div className="space-y-2">
                  <Input
                    value={bg.name}
                    onChange={(e) => {
                      setBackgroundImages(prev =>
                        prev.map(item =>
                          item.id === bg.id ? { ...item, name: e.target.value } : item
                        )
                      )
                    }}
                    className="text-center"
                  />
                  
                  <div className="flex gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      className="flex-1"
                      onClick={() => handleBackgroundUpload(bg.id)}
                    >
                      <Upload className="h-4 w-4 mr-1" />
                      Upload
                    </Button>
                    <Button
                      variant={bg.isActive ? "destructive" : "default"}
                      size="sm"
                      onClick={() => toggleBackground(bg.id)}
                    >
                      {bg.isActive ? "Disable" : "Enable"}
                    </Button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Hashtag Settings */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Hash className="h-5 w-5" />
            <span>Hashtag Settings</span>
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="text-sm font-medium">Default Hashtags</label>
            <Textarea
              value={hashtagSettings.defaultHashtags}
              onChange={(e) => setHashtagSettings(prev => ({ ...prev, defaultHashtags: e.target.value }))}
              placeholder="Enter default hashtags separated by spaces"
              rows={3}
            />
            <p className="text-xs text-muted-foreground mt-1">
              These hashtags will be automatically added to every video
            </p>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="text-sm font-medium">Max Hashtags</label>
              <Input
                type="number"
                value={hashtagSettings.maxHashtags}
                onChange={(e) => setHashtagSettings(prev => ({ ...prev, maxHashtags: parseInt(e.target.value) }))}
                min="1"
                max="50"
              />
            </div>
            <div className="flex items-center space-x-2 pt-6">
              <input
                type="checkbox"
                id="autoGenerate"
                checked={hashtagSettings.autoGenerate}
                onChange={(e) => setHashtagSettings(prev => ({ ...prev, autoGenerate: e.target.checked }))}
                className="rounded"
              />
              <label htmlFor="autoGenerate" className="text-sm font-medium">
                Auto-generate hashtags using AI
              </label>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Processing Settings */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <SettingsIcon className="h-5 w-5" />
            <span>Processing Settings</span>
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="text-sm font-medium">Output Quality</label>
              <select 
                value={processingSettings.outputQuality}
                onChange={(e) => setProcessingSettings(prev => ({ ...prev, outputQuality: e.target.value }))}
                className="w-full px-3 py-2 border rounded-md text-sm"
              >
                <option value="high">High (Best Quality)</option>
                <option value="medium">Medium (Balanced)</option>
                <option value="low">Low (Faster Processing)</option>
              </select>
            </div>
            
            <div>
              <label className="text-sm font-medium">Max File Size (MB)</label>
              <Input
                type="number"
                value={processingSettings.maxFileSize}
                onChange={(e) => setProcessingSettings(prev => ({ ...prev, maxFileSize: parseInt(e.target.value) }))}
                min="10"
                max="500"
              />
            </div>
          </div>

          <div>
            <label className="text-sm font-medium">Notification Email</label>
            <Input
              type="email"
              value={processingSettings.notificationEmail}
              onChange={(e) => setProcessingSettings(prev => ({ ...prev, notificationEmail: e.target.value }))}
              placeholder="your@email.com"
            />
            <p className="text-xs text-muted-foreground mt-1">
              Get notified when video processing is complete
            </p>
          </div>

          <div className="flex items-center space-x-2">
            <input
              type="checkbox"
              id="autoPost"
              checked={processingSettings.autoPost}
              onChange={(e) => setProcessingSettings(prev => ({ ...prev, autoPost: e.target.checked }))}
              className="rounded"
            />
            <label htmlFor="autoPost" className="text-sm font-medium">
              Automatically post to Instagram after processing
            </label>
          </div>
        </CardContent>
      </Card>

      {/* Save Button */}
      <div className="flex justify-end">
        <Button onClick={handleSaveSettings} size="lg">
          <Save className="mr-2 h-4 w-4" />
          Save Settings
        </Button>
      </div>
    </div>
  )
}