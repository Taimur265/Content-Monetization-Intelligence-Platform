import { useQuery } from '@tanstack/react-query'
import { dashboardApi } from '../services/api'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import { TrendingUp, TrendingDown, DollarSign, Briefcase, ArrowUpRight } from 'lucide-react'
import clsx from 'clsx'

const COLORS = ['#0ea5e9', '#8b5cf6', '#f59e0b', '#10b981', '#ef4444', '#6366f1']

export default function Dashboard() {
  const { data: summary, isLoading: summaryLoading } = useQuery({
    queryKey: ['dashboard-summary'],
    queryFn: () => dashboardApi.getSummary(30).then(res => res.data),
  })

  const { data: trends } = useQuery({
    queryKey: ['dashboard-trends'],
    queryFn: () => dashboardApi.getTrends(90).then(res => res.data),
  })

  const { data: topContent } = useQuery({
    queryKey: ['dashboard-top-content'],
    queryFn: () => dashboardApi.getTopContent(5, 30).then(res => res.data),
  })

  if (summaryLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  const platformData = summary?.by_platform
    ? Object.entries(summary.by_platform).map(([name, value]) => ({
        name: name.replace('_', ' ').toUpperCase(),
        value: value as number,
      }))
    : []

  const isPositiveChange = (summary?.change_percent || 0) >= 0

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">Overview of your creator revenue</p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Total Revenue (30d)</p>
              <p className="text-2xl font-bold text-gray-900">
                ${summary?.total_revenue?.toLocaleString() || '0'}
              </p>
            </div>
            <div className="p-3 bg-primary-50 rounded-lg">
              <DollarSign className="w-6 h-6 text-primary-600" />
            </div>
          </div>
          <div className={clsx(
            'flex items-center mt-2 text-sm',
            isPositiveChange ? 'text-green-600' : 'text-red-600'
          )}>
            {isPositiveChange ? (
              <TrendingUp className="w-4 h-4 mr-1" />
            ) : (
              <TrendingDown className="w-4 h-4 mr-1" />
            )}
            {Math.abs(summary?.change_percent || 0).toFixed(1)}% from last period
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Previous Period</p>
              <p className="text-2xl font-bold text-gray-900">
                ${summary?.previous_period_revenue?.toLocaleString() || '0'}
              </p>
            </div>
            <div className="p-3 bg-gray-100 rounded-lg">
              <DollarSign className="w-6 h-6 text-gray-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Active Deals</p>
              <p className="text-2xl font-bold text-gray-900">
                {summary?.active_deals || 0}
              </p>
            </div>
            <div className="p-3 bg-purple-50 rounded-lg">
              <Briefcase className="w-6 h-6 text-purple-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Revenue Sources</p>
              <p className="text-2xl font-bold text-gray-900">
                {platformData.length}
              </p>
            </div>
            <div className="p-3 bg-green-50 rounded-lg">
              <ArrowUpRight className="w-6 h-6 text-green-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Revenue Trend */}
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Revenue Trend</h3>
          <div className="h-64">
            {trends?.daily?.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trends.daily}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis
                    dataKey="date"
                    fontSize={12}
                    tickFormatter={(value) => new Date(value).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                  />
                  <YAxis fontSize={12} />
                  <Tooltip
                    formatter={(value: number) => [`$${value.toFixed(2)}`, 'Revenue']}
                    labelFormatter={(label) => new Date(label).toLocaleDateString()}
                  />
                  <Line
                    type="monotone"
                    dataKey="amount"
                    stroke="#0ea5e9"
                    strokeWidth={2}
                    dot={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-full text-gray-500">
                No revenue data yet
              </div>
            )}
          </div>
        </div>

        {/* Revenue by Platform */}
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Revenue by Platform</h3>
          <div className="h-64">
            {platformData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={platformData}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={80}
                    paddingAngle={5}
                    dataKey="value"
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    labelLine={false}
                  >
                    {platformData.map((_, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(value: number) => `$${value.toFixed(2)}`} />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-full text-gray-500">
                No platform data yet
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Top Content */}
      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Top Earning Content</h3>
        {topContent?.top_content?.length > 0 ? (
          <div className="space-y-3">
            {topContent.top_content.map((content: any, index: number) => (
              <div
                key={content.content_id}
                className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
              >
                <div className="flex items-center">
                  <span className="w-6 h-6 flex items-center justify-center bg-primary-100 text-primary-600 rounded-full text-sm font-medium mr-3">
                    {index + 1}
                  </span>
                  <span className="text-sm font-medium text-gray-900">
                    {content.title || content.content_id}
                  </span>
                </div>
                <span className="text-sm font-semibold text-gray-900">
                  ${content.revenue.toLocaleString()}
                </span>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-gray-500 text-center py-8">No content data yet</p>
        )}
      </div>
    </div>
  )
}
