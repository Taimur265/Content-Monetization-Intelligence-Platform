import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { affiliatesApi } from '../services/api'
import { Plus, Link as LinkIcon, MousePointer, ShoppingCart, DollarSign } from 'lucide-react'

export default function Affiliates() {
  const queryClient = useQueryClient()
  const [showForm, setShowForm] = useState(false)
  const [formData, setFormData] = useState({
    network_name: '',
    program_name: '',
    commission_type: 'percentage',
    commission_rate: '',
    cookie_duration_days: '',
  })

  const { data: programs, isLoading } = useQuery({
    queryKey: ['affiliate-programs'],
    queryFn: () => affiliatesApi.listPrograms().then(res => res.data),
  })

  const { data: summary } = useQuery({
    queryKey: ['affiliate-summary'],
    queryFn: () => affiliatesApi.getSummary().then(res => res.data),
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => affiliatesApi.createProgram(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['affiliate-programs'] })
      queryClient.invalidateQueries({ queryKey: ['affiliate-summary'] })
      setShowForm(false)
      setFormData({
        network_name: '',
        program_name: '',
        commission_type: 'percentage',
        commission_rate: '',
        cookie_duration_days: '',
      })
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    createMutation.mutate({
      ...formData,
      commission_rate: parseFloat(formData.commission_rate),
      cookie_duration_days: formData.cookie_duration_days ? parseInt(formData.cookie_duration_days) : null,
    })
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Affiliates</h1>
          <p className="text-gray-600">Track your affiliate marketing performance</p>
        </div>
        <button
          onClick={() => setShowForm(true)}
          className="btn-primary flex items-center"
        >
          <Plus className="w-4 h-4 mr-2" />
          Add Program
        </button>
      </div>

      {/* Summary Cards */}
      {summary && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Total Commission</p>
                <p className="text-2xl font-bold text-gray-900">
                  ${summary.total_commission.toLocaleString()}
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
                <p className="text-sm text-gray-600">Total Clicks</p>
                <p className="text-2xl font-bold text-gray-900">
                  {summary.total_clicks.toLocaleString()}
                </p>
              </div>
              <div className="p-3 bg-blue-50 rounded-lg">
                <MousePointer className="w-6 h-6 text-blue-600" />
              </div>
            </div>
          </div>
          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Conversions</p>
                <p className="text-2xl font-bold text-gray-900">
                  {summary.total_conversions.toLocaleString()}
                </p>
              </div>
              <div className="p-3 bg-purple-50 rounded-lg">
                <ShoppingCart className="w-6 h-6 text-purple-600" />
              </div>
            </div>
          </div>
          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Conversion Rate</p>
                <p className="text-2xl font-bold text-gray-900">
                  {summary.conversion_rate}%
                </p>
              </div>
              <div className="p-3 bg-orange-50 rounded-lg">
                <LinkIcon className="w-6 h-6 text-orange-600" />
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Add Program Form */}
      {showForm && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Add Affiliate Program</h3>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="label">Network Name</label>
                <input
                  type="text"
                  value={formData.network_name}
                  onChange={(e) => setFormData({ ...formData, network_name: e.target.value })}
                  className="input"
                  placeholder="e.g., Amazon Associates, Impact"
                  required
                />
              </div>
              <div>
                <label className="label">Program Name</label>
                <input
                  type="text"
                  value={formData.program_name}
                  onChange={(e) => setFormData({ ...formData, program_name: e.target.value })}
                  className="input"
                  required
                />
              </div>
              <div>
                <label className="label">Commission Type</label>
                <select
                  value={formData.commission_type}
                  onChange={(e) => setFormData({ ...formData, commission_type: e.target.value })}
                  className="input"
                >
                  <option value="percentage">Percentage</option>
                  <option value="flat">Flat Rate</option>
                </select>
              </div>
              <div>
                <label className="label">Commission Rate</label>
                <input
                  type="number"
                  step="0.01"
                  value={formData.commission_rate}
                  onChange={(e) => setFormData({ ...formData, commission_rate: e.target.value })}
                  className="input"
                  required
                />
              </div>
              <div>
                <label className="label">Cookie Duration (days)</label>
                <input
                  type="number"
                  value={formData.cookie_duration_days}
                  onChange={(e) => setFormData({ ...formData, cookie_duration_days: e.target.value })}
                  className="input"
                />
              </div>
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setShowForm(false)} className="btn-secondary">
                Cancel
              </button>
              <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
                {createMutation.isPending ? 'Saving...' : 'Add Program'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Programs List */}
      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Your Programs</h3>
        {isLoading ? (
          <div className="flex items-center justify-center h-32">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>
        ) : programs?.length > 0 ? (
          <div className="space-y-4">
            {programs.map((program: any) => (
              <div
                key={program.id}
                className="flex items-center justify-between p-4 bg-gray-50 rounded-lg"
              >
                <div>
                  <h4 className="font-medium text-gray-900">{program.program_name}</h4>
                  <p className="text-sm text-gray-500">{program.network_name}</p>
                </div>
                <div className="text-right">
                  <p className="font-semibold text-gray-900">
                    ${program.total_commission.toLocaleString()}
                  </p>
                  <p className="text-sm text-gray-500">
                    {program.total_clicks} clicks | {program.total_conversions} conversions
                  </p>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-center text-gray-500 py-8">
            No affiliate programs yet. Add your first program to start tracking.
          </p>
        )}
      </div>
    </div>
  )
}
