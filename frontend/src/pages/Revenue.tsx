import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { revenueApi } from '../services/api'
import { Plus, Trash2, RefreshCw } from 'lucide-react'
import clsx from 'clsx'

const platforms = [
  { value: 'youtube_adsense', label: 'YouTube AdSense' },
  { value: 'tiktok_creator_fund', label: 'TikTok Creator Fund' },
  { value: 'sponsorship', label: 'Sponsorship' },
  { value: 'affiliate', label: 'Affiliate' },
  { value: 'merchandise', label: 'Merchandise' },
  { value: 'membership', label: 'Membership' },
  { value: 'other', label: 'Other' },
]

export default function Revenue() {
  const queryClient = useQueryClient()
  const [showForm, setShowForm] = useState(false)
  const [formData, setFormData] = useState({
    platform: 'youtube_adsense',
    amount: '',
    date_earned: new Date().toISOString().split('T')[0],
    source_name: '',
    content_title: '',
    notes: '',
  })

  const { data: entries, isLoading } = useQuery({
    queryKey: ['revenue-entries'],
    queryFn: () => revenueApi.list().then(res => res.data),
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => revenueApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['revenue-entries'] })
      setShowForm(false)
      setFormData({
        platform: 'youtube_adsense',
        amount: '',
        date_earned: new Date().toISOString().split('T')[0],
        source_name: '',
        content_title: '',
        notes: '',
      })
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => revenueApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['revenue-entries'] })
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    createMutation.mutate({
      ...formData,
      amount: parseFloat(formData.amount),
      date_earned: new Date(formData.date_earned).toISOString(),
    })
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Revenue</h1>
          <p className="text-gray-600">Track all your income sources</p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => revenueApi.syncYouTube()}
            className="btn-secondary flex items-center"
          >
            <RefreshCw className="w-4 h-4 mr-2" />
            Sync YouTube
          </button>
          <button
            onClick={() => setShowForm(true)}
            className="btn-primary flex items-center"
          >
            <Plus className="w-4 h-4 mr-2" />
            Add Entry
          </button>
        </div>
      </div>

      {/* Add Entry Form */}
      {showForm && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Add Revenue Entry</h3>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="label">Platform</label>
                <select
                  value={formData.platform}
                  onChange={(e) => setFormData({ ...formData, platform: e.target.value })}
                  className="input"
                >
                  {platforms.map(p => (
                    <option key={p.value} value={p.value}>{p.label}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="label">Amount ($)</label>
                <input
                  type="number"
                  step="0.01"
                  value={formData.amount}
                  onChange={(e) => setFormData({ ...formData, amount: e.target.value })}
                  className="input"
                  required
                />
              </div>
              <div>
                <label className="label">Date Earned</label>
                <input
                  type="date"
                  value={formData.date_earned}
                  onChange={(e) => setFormData({ ...formData, date_earned: e.target.value })}
                  className="input"
                  required
                />
              </div>
              <div>
                <label className="label">Source Name</label>
                <input
                  type="text"
                  value={formData.source_name}
                  onChange={(e) => setFormData({ ...formData, source_name: e.target.value })}
                  className="input"
                  placeholder="e.g., Brand name, program"
                />
              </div>
              <div>
                <label className="label">Content Title</label>
                <input
                  type="text"
                  value={formData.content_title}
                  onChange={(e) => setFormData({ ...formData, content_title: e.target.value })}
                  className="input"
                  placeholder="Associated video/content"
                />
              </div>
              <div>
                <label className="label">Notes</label>
                <input
                  type="text"
                  value={formData.notes}
                  onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                  className="input"
                />
              </div>
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setShowForm(false)} className="btn-secondary">
                Cancel
              </button>
              <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
                {createMutation.isPending ? 'Saving...' : 'Save Entry'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Revenue Table */}
      <div className="card overflow-hidden">
        {isLoading ? (
          <div className="flex items-center justify-center h-32">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>
        ) : entries?.length > 0 ? (
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Platform</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Source</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Content</th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Amount</th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {entries.map((entry: any) => (
                <tr key={entry.id}>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {new Date(entry.date_earned).toLocaleDateString()}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={clsx(
                      'px-2 py-1 text-xs font-medium rounded-full',
                      entry.platform === 'youtube_adsense' && 'bg-red-100 text-red-700',
                      entry.platform === 'tiktok_creator_fund' && 'bg-gray-100 text-gray-700',
                      entry.platform === 'sponsorship' && 'bg-purple-100 text-purple-700',
                      entry.platform === 'affiliate' && 'bg-blue-100 text-blue-700',
                      entry.platform === 'merchandise' && 'bg-green-100 text-green-700',
                      entry.platform === 'membership' && 'bg-yellow-100 text-yellow-700',
                    )}>
                      {entry.platform.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {entry.source_name || '-'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {entry.content_title || '-'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 text-right font-medium">
                    ${entry.amount.toLocaleString()}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-right">
                    <button
                      onClick={() => deleteMutation.mutate(entry.id)}
                      className="text-red-600 hover:text-red-800"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div className="text-center py-8 text-gray-500">
            No revenue entries yet. Add your first entry to get started.
          </div>
        )}
      </div>
    </div>
  )
}
