import { useState, useEffect, useCallback } from 'react'
import { settingsApi, Settings } from '@/lib/api'
import toast from 'react-hot-toast'

interface UseSettingsReturn {
  settings: Settings | null
  isLoading: boolean
  isSaving: boolean
  error: string | null
  updateSettings: (newSettings: Partial<Settings>) => Promise<void>
  testInstagramConnection: () => Promise<boolean>
  refreshSettings: () => Promise<void>
}

const defaultSettings: Settings = {
  instagram: {
    accessToken: '',
    userId: '',
    isConnected: false,
  },
  hashtags: {
    defaultHashtags: '#video #content #instagram',
    maxHashtags: 30,
    autoGenerate: true,
  },
  processing: {
    outputQuality: 'high',
    maxFileSize: 100,
    autoPost: false,
    notificationEmail: '',
  },
}

export function useSettings(): UseSettingsReturn {
  const [settings, setSettings] = useState<Settings | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isSaving, setIsSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const loadSettings = useCallback(async () => {
    setIsLoading(true)
    setError(null)

    try {
      const data = await settingsApi.getSettings()
      setSettings(data)
    } catch (error: any) {
      console.error('Error loading settings:', error)
      setError(error.response?.data?.message || 'Failed to load settings')
      
      // Use default settings as fallback
      setSettings(defaultSettings)
      
      if (error.response?.status !== 404) {
        toast.error('Failed to load settings, using defaults')
      }
    } finally {
      setIsLoading(false)
    }
  }, [])

  const updateSettings = useCallback(async (newSettings: Partial<Settings>) => {
    if (!settings) return

    setIsSaving(true)
    setError(null)

    try {
      const updatedSettings = await settingsApi.updateSettings(newSettings)
      setSettings(updatedSettings)
      toast.success('Settings saved successfully!')
    } catch (error: any) {
      console.error('Error saving settings:', error)
      setError(error.response?.data?.message || 'Failed to save settings')
      toast.error('Failed to save settings')
    } finally {
      setIsSaving(false)
    }
  }, [settings])

  const testInstagramConnection = useCallback(async (): Promise<boolean> => {
    try {
      const result = await settingsApi.testInstagramConnection()
      
      if (result.success) {
        toast.success('Instagram connection successful!')
        
        // Update connection status
        if (settings) {
          setSettings(prev => prev ? {
            ...prev,
            instagram: {
              ...prev.instagram,
              isConnected: true,
            }
          } : prev)
        }
        
        return true
      } else {
        toast.error(result.message || 'Instagram connection failed')
        
        // Update connection status
        if (settings) {
          setSettings(prev => prev ? {
            ...prev,
            instagram: {
              ...prev.instagram,
              isConnected: false,
            }
          } : prev)
        }
        
        return false
      }
    } catch (error: any) {
      console.error('Error testing Instagram connection:', error)
      toast.error(error.response?.data?.message || 'Failed to test Instagram connection')
      
      // Update connection status
      if (settings) {
        setSettings(prev => prev ? {
          ...prev,
          instagram: {
            ...prev.instagram,
            isConnected: false,
          }
        } : prev)
      }
      
      return false
    }
  }, [settings])

  const refreshSettings = useCallback(async () => {
    await loadSettings()
  }, [loadSettings])

  // Load settings on mount
  useEffect(() => {
    loadSettings()
  }, [loadSettings])

  return {
    settings,
    isLoading,
    isSaving,
    error,
    updateSettings,
    testInstagramConnection,
    refreshSettings,
  }
}