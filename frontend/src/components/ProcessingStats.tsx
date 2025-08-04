'use client'

import { useState } from 'react'
import { 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  BarChart,
  Bar
} from 'recharts'

const processingData = [
  { name: '00:00', videos: 4, success: 4, failed: 0 },
  { name: '04:00', videos: 8, success: 7, failed: 1 },
  { name: '08:00', videos: 15, success: 14, failed: 1 },
  { name: '12:00', videos: 12, success: 12, failed: 0 },
  { name: '16:00', videos: 18, success: 17, failed: 1 },
  { name: '20:00', videos: 10, success: 10, failed: 0 },
]

const performanceData = [
  { step: 'Download', avgTime: 2.3, maxTime: 4.1 },
  { step: 'Process', avgTime: 8.7, maxTime: 15.2 },
  { step: 'Upload', avgTime: 3.2, maxTime: 6.8 },
  { step: 'Instagram', avgTime: 4.1, maxTime: 8.9 },
]

export function ProcessingStats() {
  const [activeTab, setActiveTab] = useState<'volume' | 'performance'>('volume')

  return (
    <div className="card p-6">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-medium text-gray-900">Processing Statistics</h3>
        <div className="flex space-x-1 bg-gray-100 rounded-lg p-1">
          <button
            onClick={() => setActiveTab('volume')}
            className={`px-3 py-1 rounded-md text-sm font-medium transition-colors duration-200 ${
              activeTab === 'volume'
                ? 'bg-white text-gray-900 shadow-sm'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            Volume
          </button>
          <button
            onClick={() => setActiveTab('performance')}
            className={`px-3 py-1 rounded-md text-sm font-medium transition-colors duration-200 ${
              activeTab === 'performance'
                ? 'bg-white text-gray-900 shadow-sm'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            Performance
          </button>
        </div>
      </div>

      <div className="h-80">
        {activeTab === 'volume' ? (
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={processingData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis 
                dataKey="name" 
                stroke="#6b7280"
                fontSize={12}
              />
              <YAxis 
                stroke="#6b7280"
                fontSize={12}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#fff',
                  border: '1px solid #e5e7eb',
                  borderRadius: '8px',
                  boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                }}
              />
              <Area
                type="monotone"
                dataKey="success"
                stackId="1"
                stroke="#22c55e"
                fill="#22c55e"
                fillOpacity={0.8}
                name="Successful"
              />
              <Area
                type="monotone"
                dataKey="failed"
                stackId="1"
                stroke="#ef4444"
                fill="#ef4444"
                fillOpacity={0.8}
                name="Failed"
              />
            </AreaChart>
          </ResponsiveContainer>
        ) : (
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={performanceData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis 
                dataKey="step" 
                stroke="#6b7280"
                fontSize={12}
              />
              <YAxis 
                stroke="#6b7280"
                fontSize={12}
                label={{ value: 'Time (seconds)', angle: -90, position: 'insideLeft' }}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#fff',
                  border: '1px solid #e5e7eb',
                  borderRadius: '8px',
                  boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                }}
              />
              <Bar
                dataKey="avgTime"
                fill="#3b82f6"
                name="Average Time"
                radius={[4, 4, 0, 0]}
              />
              <Bar
                dataKey="maxTime"
                fill="#93c5fd"
                name="Max Time"
                radius={[4, 4, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        )}
      </div>

      <div className="mt-4 grid grid-cols-3 gap-4 pt-4 border-t border-gray-200">
        <div className="text-center">
          <p className="text-2xl font-semibold text-gray-900">98.5%</p>
          <p className="text-sm text-gray-500">Success Rate</p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-semibold text-gray-900">6.2s</p>
          <p className="text-sm text-gray-500">Avg Processing</p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-semibold text-gray-900">47</p>
          <p className="text-sm text-gray-500">Today's Total</p>
        </div>
      </div>
    </div>
  )
}