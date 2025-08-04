'use client'

import { useState } from 'react'
import toast from 'react-hot-toast'
import { 
  PlayIcon, 
  PauseIcon, 
  ArrowPathIcon,
  ClipboardDocumentCheckIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline'

export function QuickActions() {
  const [isServiceRunning, setIsServiceRunning] = useState(true)
  const [isLoading, setIsLoading] = useState(false)

  const handleServiceToggle = async () => {
    setIsLoading(true)
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000))
      setIsServiceRunning(!isServiceRunning)
      toast.success(
        isServiceRunning ? 'Service paused successfully' : 'Service resumed successfully'
      )
    } catch (error) {
      toast.error('Failed to update service status')
    } finally {
      setIsLoading(false)
    }
  }

  const handleHealthCheck = async () => {
    setIsLoading(true)
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 500))
      toast.success('All systems operational')
    } catch (error) {
      toast.error('Health check failed')
    } finally {
      setIsLoading(false)
    }
  }

  const handleClearQueue = async () => {
    if (!confirm('Are you sure you want to clear the processing queue?')) {
      return
    }

    setIsLoading(true)
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 800))
      toast.success('Processing queue cleared')
    } catch (error) {
      toast.error('Failed to clear queue')
    } finally {
      setIsLoading(false)
    }
  }

  const handleRestartService = async () => {
    if (!confirm('Are you sure you want to restart the service?')) {
      return
    }

    setIsLoading(true)
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 2000))
      toast.success('Service restarted successfully')
    } catch (error) {
      toast.error('Failed to restart service')
    } finally {
      setIsLoading(false)
    }
  }

  const actions = [
    {
      name: isServiceRunning ? 'Pause Service' : 'Resume Service',
      description: isServiceRunning ? 'Temporarily pause processing' : 'Resume video processing',
      icon: isServiceRunning ? PauseIcon : PlayIcon,
      color: isServiceRunning ? 'text-warning-600' : 'text-success-600',
      bgColor: isServiceRunning ? 'bg-warning-100' : 'bg-success-100',
      hoverColor: isServiceRunning ? 'hover:bg-warning-200' : 'hover:bg-success-200',
      onClick: handleServiceToggle,
    },
    {
      name: 'Health Check',
      description: 'Check all service components',
      icon: ClipboardDocumentCheckIcon,
      color: 'text-primary-600',
      bgColor: 'bg-primary-100',
      hoverColor: 'hover:bg-primary-200',
      onClick: handleHealthCheck,
    },
    {
      name: 'Clear Queue',
      description: 'Clear pending video queue',
      icon: ExclamationTriangleIcon,
      color: 'text-error-600',
      bgColor: 'bg-error-100',
      hoverColor: 'hover:bg-error-200',
      onClick: handleClearQueue,
    },
    {
      name: 'Restart Service',
      description: 'Restart the entire service',
      icon: ArrowPathIcon,
      color: 'text-gray-600',
      bgColor: 'bg-gray-100',
      hoverColor: 'hover:bg-gray-200',
      onClick: handleRestartService,
    },
  ]

  return (
    <div className="card p-6">
      <h3 className="text-lg font-medium text-gray-900 mb-4">Quick Actions</h3>
      
      <div className="space-y-3">
        {actions.map((action) => (
          <button
            key={action.name}
            onClick={action.onClick}
            disabled={isLoading}
            className={`w-full text-left p-4 rounded-lg border border-gray-200 transition-all duration-200 ${action.hoverColor} hover:border-gray-300 disabled:opacity-50 disabled:cursor-not-allowed`}
          >
            <div className="flex items-center">
              <div className={`flex-shrink-0 p-2 rounded-lg ${action.bgColor}`}>
                <action.icon className={`h-5 w-5 ${action.color}`} />
              </div>
              <div className="ml-3 flex-1">
                <p className="text-sm font-medium text-gray-900">{action.name}</p>
                <p className="text-xs text-gray-500">{action.description}</p>
              </div>
            </div>
          </button>
        ))}
      </div>

      <div className="mt-6 pt-4 border-t border-gray-200">
        <div className="flex items-center justify-between text-sm">
          <span className="text-gray-500">Service Status</span>
          <span className={`font-medium ${
            isServiceRunning ? 'text-success-600' : 'text-warning-600'
          }`}>
            {isServiceRunning ? 'Running' : 'Paused'}
          </span>
        </div>
        <div className="flex items-center justify-between text-sm mt-2">
          <span className="text-gray-500">Last Restart</span>
          <span className="text-gray-900">2 hours ago</span>
        </div>
      </div>
    </div>
  )
}