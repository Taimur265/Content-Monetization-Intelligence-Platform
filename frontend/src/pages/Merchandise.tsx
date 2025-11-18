import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { merchandiseApi } from '../services/api'
import { Plus, Package, DollarSign, TrendingUp, AlertTriangle } from 'lucide-react'

export default function Merchandise() {
  const queryClient = useQueryClient()
  const [showForm, setShowForm] = useState(false)
  const [formData, setFormData] = useState({
    store_platform: 'shopify',
    product_name: '',
    sku: '',
    cost_price: '',
    sale_price: '',
    current_inventory: '',
  })

  const { data: products, isLoading } = useQuery({
    queryKey: ['merchandise-products'],
    queryFn: () => merchandiseApi.listProducts().then(res => res.data),
  })

  const { data: profitAnalysis } = useQuery({
    queryKey: ['merchandise-profit'],
    queryFn: () => merchandiseApi.getProfitAnalysis(30).then(res => res.data),
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => merchandiseApi.createProduct(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['merchandise-products'] })
      queryClient.invalidateQueries({ queryKey: ['merchandise-profit'] })
      setShowForm(false)
      setFormData({
        store_platform: 'shopify',
        product_name: '',
        sku: '',
        cost_price: '',
        sale_price: '',
        current_inventory: '',
      })
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    createMutation.mutate({
      ...formData,
      cost_price: formData.cost_price ? parseFloat(formData.cost_price) : null,
      sale_price: parseFloat(formData.sale_price),
      current_inventory: formData.current_inventory ? parseInt(formData.current_inventory) : null,
    })
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Merchandise</h1>
          <p className="text-gray-600">Track your merchandise sales and inventory</p>
        </div>
        <button
          onClick={() => setShowForm(true)}
          className="btn-primary flex items-center"
        >
          <Plus className="w-4 h-4 mr-2" />
          Add Product
        </button>
      </div>

      {/* Summary Cards */}
      {profitAnalysis && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Total Revenue</p>
                <p className="text-2xl font-bold text-gray-900">
                  ${profitAnalysis.total_revenue.toLocaleString()}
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
                <p className="text-sm text-gray-600">Total Profit</p>
                <p className="text-2xl font-bold text-gray-900">
                  ${profitAnalysis.total_profit.toLocaleString()}
                </p>
              </div>
              <div className="p-3 bg-blue-50 rounded-lg">
                <TrendingUp className="w-6 h-6 text-blue-600" />
              </div>
            </div>
          </div>
          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Profit Margin</p>
                <p className="text-2xl font-bold text-gray-900">
                  {profitAnalysis.profit_margin}%
                </p>
              </div>
              <div className="p-3 bg-purple-50 rounded-lg">
                <TrendingUp className="w-6 h-6 text-purple-600" />
              </div>
            </div>
          </div>
          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Products</p>
                <p className="text-2xl font-bold text-gray-900">
                  {products?.length || 0}
                </p>
              </div>
              <div className="p-3 bg-orange-50 rounded-lg">
                <Package className="w-6 h-6 text-orange-600" />
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Add Product Form */}
      {showForm && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Add Product</h3>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="label">Store Platform</label>
                <select
                  value={formData.store_platform}
                  onChange={(e) => setFormData({ ...formData, store_platform: e.target.value })}
                  className="input"
                >
                  <option value="shopify">Shopify</option>
                  <option value="spring">Spring</option>
                  <option value="teespring">Teespring</option>
                  <option value="other">Other</option>
                </select>
              </div>
              <div>
                <label className="label">Product Name</label>
                <input
                  type="text"
                  value={formData.product_name}
                  onChange={(e) => setFormData({ ...formData, product_name: e.target.value })}
                  className="input"
                  required
                />
              </div>
              <div>
                <label className="label">SKU</label>
                <input
                  type="text"
                  value={formData.sku}
                  onChange={(e) => setFormData({ ...formData, sku: e.target.value })}
                  className="input"
                />
              </div>
              <div>
                <label className="label">Cost Price ($)</label>
                <input
                  type="number"
                  step="0.01"
                  value={formData.cost_price}
                  onChange={(e) => setFormData({ ...formData, cost_price: e.target.value })}
                  className="input"
                />
              </div>
              <div>
                <label className="label">Sale Price ($)</label>
                <input
                  type="number"
                  step="0.01"
                  value={formData.sale_price}
                  onChange={(e) => setFormData({ ...formData, sale_price: e.target.value })}
                  className="input"
                  required
                />
              </div>
              <div>
                <label className="label">Current Inventory</label>
                <input
                  type="number"
                  value={formData.current_inventory}
                  onChange={(e) => setFormData({ ...formData, current_inventory: e.target.value })}
                  className="input"
                />
              </div>
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setShowForm(false)} className="btn-secondary">
                Cancel
              </button>
              <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
                {createMutation.isPending ? 'Saving...' : 'Add Product'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Products Grid */}
      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Your Products</h3>
        {isLoading ? (
          <div className="flex items-center justify-center h-32">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>
        ) : products?.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {products.map((product: any) => (
              <div
                key={product.id}
                className="p-4 bg-gray-50 rounded-lg border border-gray-200"
              >
                <div className="flex items-start justify-between mb-2">
                  <h4 className="font-medium text-gray-900">{product.product_name}</h4>
                  {product.current_inventory && product.current_inventory <= product.low_stock_threshold && (
                    <AlertTriangle className="w-5 h-5 text-yellow-500" />
                  )}
                </div>
                <p className="text-sm text-gray-500 mb-3">{product.store_platform}</p>
                <div className="space-y-1 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-500">Price:</span>
                    <span className="font-medium">${product.sale_price}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Sold:</span>
                    <span className="font-medium">{product.total_units_sold} units</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Revenue:</span>
                    <span className="font-medium">${product.total_revenue.toLocaleString()}</span>
                  </div>
                  {product.current_inventory !== null && (
                    <div className="flex justify-between">
                      <span className="text-gray-500">Stock:</span>
                      <span className="font-medium">{product.current_inventory}</span>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-center text-gray-500 py-8">
            No products yet. Add your first product to start tracking.
          </p>
        )}
      </div>
    </div>
  )
}
