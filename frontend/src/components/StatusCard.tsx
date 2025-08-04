import { ReactNode } from 'react'

interface StatusCardProps {
  title: string
  value: string | number
  status: 'success' | 'warning' | 'error' | 'info'
  icon: React.ComponentType<{ className?: string }>
  subtitle?: string
}

const statusConfig = {
  success: {
    bgColor: 'bg-success-50',
    textColor: 'text-success-600',
    badgeColor: 'badge-success',
  },
  warning: {
    bgColor: 'bg-warning-50',
    textColor: 'text-warning-600',
    badgeColor: 'badge-warning',
  },
  error: {
    bgColor: 'bg-error-50',
    textColor: 'text-error-600',
    badgeColor: 'badge-error',
  },
  info: {
    bgColor: 'bg-primary-50',
    textColor: 'text-primary-600',
    badgeColor: 'badge-info',
  },
}

export function StatusCard({ title, value, status, icon: Icon, subtitle }: StatusCardProps) {
  const config = statusConfig[status]

  return (
    <div className="card p-6">
      <div className="flex items-center">
        <div className={`flex-shrink-0 p-3 rounded-lg ${config.bgColor}`}>
          <Icon className={`h-6 w-6 ${config.textColor}`} />
        </div>
        <div className="ml-4 flex-1">
          <div className="flex items-center justify-between">
            <p className="text-sm font-medium text-gray-600">{title}</p>
          </div>
          <div className="flex items-baseline">
            <p className="text-2xl font-semibold text-gray-900">{value}</p>
            {subtitle && (
              <p className="ml-2 text-sm text-gray-500">{subtitle}</p>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}