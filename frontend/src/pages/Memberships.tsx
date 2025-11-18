import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { membershipsApi } from '../services/api'
import { Plus, Users, DollarSign, TrendingDown, Crown } from 'lucide-react'

export default function Memberships() {
  const queryClient = useQueryClient()
  const [showForm, setShowForm] = useState(false)
  const [formData, setFormData] = useState({
    platform: 'youtube',
  })

  const { data: memberships, isLoading } = useQuery({
    queryKey: ['memberships'],
    queryFn: () => membershipsApi.list().then(res => res.data),
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => membershipsApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['memberships'] })
      setShowForm(false)
      setFormData({ platform: 'youtube' })
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    createMutation.mutate(formData)
  }

  // Calculate totals
  const totalMembers = memberships?.reduce((sum: number, m: any) => sum + m.total_active_members, 0) || 0
  const totalMRR = memberships?.reduce((sum: number, m: any) => sum + m.monthly_recurring_revenue, 0) || 0

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Memberships</h1>
          <p className="text-gray-600">Track your membership and subscription revenue</p>
        </div>
        <button
          onClick={() => setShowForm(true)}
          className="btn-primary flex items-center"
        >
          <Plus className="w-4 h-4 mr-2" />
          Add Platform
        </button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Total Members</p>
              <p className="text-2xl font-bold text-gray-900">
                {totalMembers.toLocaleString()}
              </p>
            </div>
            <div className="p-3 bg-blue-50 rounded-lg">
              <Users className="w-6 h-6 text-blue-600" />
            </div>
          </div>
        </div>
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Monthly Recurring</p>
              <p className="text-2xl font-bold text-gray-900">
                ${totalMRR.toLocaleString()}
              </p>
            </div>
            <div className="p-3 bg-green-50 rounded-lg">
              <DollarSign className="w-6 h-6 text-green-600" />
            </div>
          </div>
        </div>
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Platforms</p>
              <p className="text-2xl font-bold text-gray-900">
                {memberships?.length || 0}
              </p>
            </div>
            <div className="p-3 bg-purple-50 rounded-lg">
              <Crown className="w-6 h-6 text-purple-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Add Platform Form */}
      {showForm && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Connect Membership Platform</h3>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="label">Platform</label>
              <select
                value={formData.platform}
                onChange={(e) => setFormData({ ...formData, platform: e.target.value })}
                className="input"
              >
                <option value="youtube">YouTube Memberships</option>
                <option value="patreon">Patreon</option>
                <option value="ko-fi">Ko-fi</option>
                <option value="buymeacoffee">Buy Me a Coffee</option>
                <option value="other">Other</option>
              </select>
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setShowForm(false)} className="btn-secondary">
                Cancel
              </button>
              <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
                {createMutation.isPending ? 'Connecting...' : 'Connect Platform'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Memberships List */}
      {isLoading ? (
        <div className="flex items-center justify-center h-32">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
        </div>
      ) : memberships?.length > 0 ? (
        <div className="space-y-6">
          {memberships.map((membership: any) => (
            <div key={membership.id} className="card">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 capitalize">
                    {membership.platform}
                  </h3>
                  {membership.last_synced && (
                    <p className="text-sm text-gray-500">
                      Last synced: {new Date(membership.last_synced).toLocaleDateString()}
                    </p>
                  )}
                </div>
                <button
                  onClick={() => membershipsApi.sync(membership.id)}
                  className="btn-secondary text-sm"
                >
                  Sync
                </button>
              </div>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                <div>
                  <p className="text-sm text-gray-500">Members</p>
                  <p className="text-lg font-semibold">{membership.total_active_members}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">MRR</p>
                  <p className="text-lg font-semibold">${membership.monthly_recurring_revenue}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Avg LTV</p>
                  <p className="text-lg font-semibold">
                    ${membership.average_lifetime_value?.toFixed(2) || '0.00'}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Churn Rate</p>
                  <p className="text-lg font-semibold flex items-center">
                    {membership.churn_rate || 0}%
                    <TrendingDown className="w-4 h-4 ml-1 text-red-500" />
                  </p>
                </div>
              </div>

              {/* Tiers */}
              {membership.tiers?.length > 0 && (
                <div>
                  <h4 className="font-medium text-gray-700 mb-2">Tiers</h4>
                  <div className="space-y-2">
                    {membership.tiers.map((tier: any) => (
                      <div
                        key={tier.id}
                        className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
                      >
                        <div>
                          <p className="font-medium text-gray-900">{tier.tier_name}</p>
                          <p className="text-sm text-gray-500">
                            ${tier.price}/{tier.billing_period}
                          </p>
                        </div>
                        <div className="text-right">
                          <p className="font-semibold">{tier.active_members} members</p>
                          <p className="text-sm text-gray-500">
                            ${tier.monthly_revenue}/mo
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      ) : (
        <div className="card text-center py-8 text-gray-500">
          No membership platforms connected. Add your first platform to start tracking.
        </div>
      )}
    </div>
  )
}
