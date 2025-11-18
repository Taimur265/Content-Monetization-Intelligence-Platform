import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { sponsorshipsApi } from '../services/api'
import { Plus, MoreVertical, CheckCircle, Clock, AlertCircle, DollarSign } from 'lucide-react'
import clsx from 'clsx'

const statusColors: Record<string, string> = {
  pitched: 'bg-gray-100 text-gray-700',
  negotiating: 'bg-yellow-100 text-yellow-700',
  confirmed: 'bg-blue-100 text-blue-700',
  in_progress: 'bg-purple-100 text-purple-700',
  completed: 'bg-green-100 text-green-700',
  cancelled: 'bg-red-100 text-red-700',
}

const statusIcons: Record<string, any> = {
  pitched: Clock,
  negotiating: AlertCircle,
  confirmed: CheckCircle,
  in_progress: Clock,
  completed: CheckCircle,
  cancelled: AlertCircle,
}

export default function Sponsorships() {
  const queryClient = useQueryClient()
  const [showForm, setShowForm] = useState(false)
  const [formData, setFormData] = useState({
    brand_name: '',
    deal_name: '',
    deal_value: '',
    brand_contact_email: '',
    payment_terms: '',
    description: '',
  })

  const { data: deals, isLoading } = useQuery({
    queryKey: ['sponsorship-deals'],
    queryFn: () => sponsorshipsApi.list().then(res => res.data),
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => sponsorshipsApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['sponsorship-deals'] })
      setShowForm(false)
      setFormData({
        brand_name: '',
        deal_name: '',
        deal_value: '',
        brand_contact_email: '',
        payment_terms: '',
        description: '',
      })
    },
  })

  const updateStatusMutation = useMutation({
    mutationFn: ({ id, status }: { id: number; status: string }) =>
      sponsorshipsApi.update(id, { status }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['sponsorship-deals'] })
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    createMutation.mutate({
      ...formData,
      deal_value: parseFloat(formData.deal_value),
    })
  }

  // Group deals by status for kanban view
  const dealsByStatus = deals?.reduce((acc: any, deal: any) => {
    if (!acc[deal.status]) acc[deal.status] = []
    acc[deal.status].push(deal)
    return acc
  }, {}) || {}

  const statuses = ['pitched', 'negotiating', 'confirmed', 'in_progress', 'completed']

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Sponsorships</h1>
          <p className="text-gray-600">Manage your brand deals and partnerships</p>
        </div>
        <button
          onClick={() => setShowForm(true)}
          className="btn-primary flex items-center"
        >
          <Plus className="w-4 h-4 mr-2" />
          New Deal
        </button>
      </div>

      {/* Add Deal Form */}
      {showForm && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Create New Deal</h3>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="label">Brand Name</label>
                <input
                  type="text"
                  value={formData.brand_name}
                  onChange={(e) => setFormData({ ...formData, brand_name: e.target.value })}
                  className="input"
                  required
                />
              </div>
              <div>
                <label className="label">Deal Name</label>
                <input
                  type="text"
                  value={formData.deal_name}
                  onChange={(e) => setFormData({ ...formData, deal_name: e.target.value })}
                  className="input"
                  required
                />
              </div>
              <div>
                <label className="label">Deal Value ($)</label>
                <input
                  type="number"
                  step="0.01"
                  value={formData.deal_value}
                  onChange={(e) => setFormData({ ...formData, deal_value: e.target.value })}
                  className="input"
                  required
                />
              </div>
              <div>
                <label className="label">Contact Email</label>
                <input
                  type="email"
                  value={formData.brand_contact_email}
                  onChange={(e) => setFormData({ ...formData, brand_contact_email: e.target.value })}
                  className="input"
                />
              </div>
              <div>
                <label className="label">Payment Terms</label>
                <input
                  type="text"
                  value={formData.payment_terms}
                  onChange={(e) => setFormData({ ...formData, payment_terms: e.target.value })}
                  className="input"
                  placeholder="e.g., 50% upfront, 50% on completion"
                />
              </div>
              <div>
                <label className="label">Description</label>
                <input
                  type="text"
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  className="input"
                />
              </div>
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setShowForm(false)} className="btn-secondary">
                Cancel
              </button>
              <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
                {createMutation.isPending ? 'Creating...' : 'Create Deal'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Kanban Board */}
      {isLoading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-4">
          {statuses.map(status => (
            <div key={status} className="bg-gray-100 rounded-lg p-4">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-semibold text-gray-700 capitalize">
                  {status.replace('_', ' ')}
                </h3>
                <span className="text-sm text-gray-500">
                  {dealsByStatus[status]?.length || 0}
                </span>
              </div>
              <div className="space-y-3">
                {dealsByStatus[status]?.map((deal: any) => {
                  const StatusIcon = statusIcons[deal.status]
                  return (
                    <div
                      key={deal.id}
                      className="bg-white rounded-lg p-4 shadow-sm border border-gray-200"
                    >
                      <div className="flex items-start justify-between mb-2">
                        <h4 className="font-medium text-gray-900 text-sm">
                          {deal.brand_name}
                        </h4>
                        <MoreVertical className="w-4 h-4 text-gray-400" />
                      </div>
                      <p className="text-xs text-gray-500 mb-2">{deal.deal_name}</p>
                      <div className="flex items-center justify-between">
                        <div className="flex items-center text-sm font-semibold text-gray-900">
                          <DollarSign className="w-4 h-4 mr-1" />
                          {deal.deal_value.toLocaleString()}
                        </div>
                        <span className={clsx(
                          'px-2 py-0.5 text-xs rounded-full',
                          statusColors[deal.status]
                        )}>
                          {deal.status.replace('_', ' ')}
                        </span>
                      </div>
                      {deal.deliverables?.length > 0 && (
                        <div className="mt-2 pt-2 border-t border-gray-100">
                          <p className="text-xs text-gray-500">
                            {deal.deliverables.filter((d: any) => d.is_completed).length}/
                            {deal.deliverables.length} deliverables
                          </p>
                        </div>
                      )}
                    </div>
                  )
                })}
                {(!dealsByStatus[status] || dealsByStatus[status].length === 0) && (
                  <p className="text-sm text-gray-400 text-center py-4">
                    No deals
                  </p>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
