import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { financialApi } from '../services/api'
import { Plus, FileText, Download, TrendingUp, Calculator } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

const expenseCategories = [
  { value: 'equipment', label: 'Equipment' },
  { value: 'software', label: 'Software' },
  { value: 'contractors', label: 'Contractors' },
  { value: 'travel', label: 'Travel' },
  { value: 'marketing', label: 'Marketing' },
  { value: 'office', label: 'Office' },
  { value: 'education', label: 'Education' },
  { value: 'other', label: 'Other' },
]

export default function Financial() {
  const queryClient = useQueryClient()
  const [showExpenseForm, setShowExpenseForm] = useState(false)
  const [expenseData, setExpenseData] = useState({
    category: 'equipment',
    description: '',
    amount: '',
    expense_date: new Date().toISOString().split('T')[0],
    vendor_name: '',
    is_tax_deductible: true,
  })

  const { data: expenses, isLoading: expensesLoading } = useQuery({
    queryKey: ['expenses'],
    queryFn: () => financialApi.listExpenses().then(res => res.data),
  })

  const { data: cashFlow } = useQuery({
    queryKey: ['cash-flow'],
    queryFn: () => financialApi.getCashFlow(6).then(res => res.data),
  })

  const { data: taxSummary } = useQuery({
    queryKey: ['tax-summary'],
    queryFn: () => financialApi.getTaxSummary(new Date().getFullYear()).then(res => res.data),
  })

  const createExpenseMutation = useMutation({
    mutationFn: (data: any) => financialApi.createExpense(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['expenses'] })
      queryClient.invalidateQueries({ queryKey: ['cash-flow'] })
      queryClient.invalidateQueries({ queryKey: ['tax-summary'] })
      setShowExpenseForm(false)
      setExpenseData({
        category: 'equipment',
        description: '',
        amount: '',
        expense_date: new Date().toISOString().split('T')[0],
        vendor_name: '',
        is_tax_deductible: true,
      })
    },
  })

  const handleExpenseSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    createExpenseMutation.mutate({
      ...expenseData,
      amount: parseFloat(expenseData.amount),
      expense_date: new Date(expenseData.expense_date).toISOString(),
    })
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Financial</h1>
          <p className="text-gray-600">Track expenses, generate reports, and plan taxes</p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => setShowExpenseForm(true)}
            className="btn-primary flex items-center"
          >
            <Plus className="w-4 h-4 mr-2" />
            Add Expense
          </button>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Total Income (YTD)</p>
              <p className="text-2xl font-bold text-gray-900">
                ${taxSummary?.total_income?.toLocaleString() || '0'}
              </p>
            </div>
            <div className="p-3 bg-green-50 rounded-lg">
              <TrendingUp className="w-6 h-6 text-green-600" />
            </div>
          </div>
        </div>
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Deductible Expenses</p>
              <p className="text-2xl font-bold text-gray-900">
                ${taxSummary?.deductible_expenses?.toLocaleString() || '0'}
              </p>
            </div>
            <div className="p-3 bg-red-50 rounded-lg">
              <FileText className="w-6 h-6 text-red-600" />
            </div>
          </div>
        </div>
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Taxable Income</p>
              <p className="text-2xl font-bold text-gray-900">
                ${taxSummary?.taxable_income?.toLocaleString() || '0'}
              </p>
            </div>
            <div className="p-3 bg-blue-50 rounded-lg">
              <Calculator className="w-6 h-6 text-blue-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Cash Flow Chart */}
      {cashFlow?.monthly_cash_flow && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Cash Flow (Last 6 Months)</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={cashFlow.monthly_cash_flow}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" fontSize={12} />
                <YAxis fontSize={12} />
                <Tooltip formatter={(value: number) => `$${value.toFixed(2)}`} />
                <Bar dataKey="revenue" fill="#10b981" name="Revenue" />
                <Bar dataKey="expenses" fill="#ef4444" name="Expenses" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Add Expense Form */}
      {showExpenseForm && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Add Expense</h3>
          <form onSubmit={handleExpenseSubmit} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="label">Category</label>
                <select
                  value={expenseData.category}
                  onChange={(e) => setExpenseData({ ...expenseData, category: e.target.value })}
                  className="input"
                >
                  {expenseCategories.map(c => (
                    <option key={c.value} value={c.value}>{c.label}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="label">Amount ($)</label>
                <input
                  type="number"
                  step="0.01"
                  value={expenseData.amount}
                  onChange={(e) => setExpenseData({ ...expenseData, amount: e.target.value })}
                  className="input"
                  required
                />
              </div>
              <div>
                <label className="label">Description</label>
                <input
                  type="text"
                  value={expenseData.description}
                  onChange={(e) => setExpenseData({ ...expenseData, description: e.target.value })}
                  className="input"
                  required
                />
              </div>
              <div>
                <label className="label">Date</label>
                <input
                  type="date"
                  value={expenseData.expense_date}
                  onChange={(e) => setExpenseData({ ...expenseData, expense_date: e.target.value })}
                  className="input"
                  required
                />
              </div>
              <div>
                <label className="label">Vendor</label>
                <input
                  type="text"
                  value={expenseData.vendor_name}
                  onChange={(e) => setExpenseData({ ...expenseData, vendor_name: e.target.value })}
                  className="input"
                />
              </div>
              <div className="flex items-center">
                <input
                  type="checkbox"
                  id="tax_deductible"
                  checked={expenseData.is_tax_deductible}
                  onChange={(e) => setExpenseData({ ...expenseData, is_tax_deductible: e.target.checked })}
                  className="mr-2"
                />
                <label htmlFor="tax_deductible" className="text-sm text-gray-700">
                  Tax Deductible
                </label>
              </div>
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setShowExpenseForm(false)} className="btn-secondary">
                Cancel
              </button>
              <button type="submit" className="btn-primary" disabled={createExpenseMutation.isPending}>
                {createExpenseMutation.isPending ? 'Saving...' : 'Add Expense'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Recent Expenses */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold">Recent Expenses</h3>
          <button className="btn-secondary text-sm flex items-center">
            <Download className="w-4 h-4 mr-2" />
            Export
          </button>
        </div>
        {expensesLoading ? (
          <div className="flex items-center justify-center h-32">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>
        ) : expenses?.length > 0 ? (
          <div className="space-y-3">
            {expenses.slice(0, 10).map((expense: any) => (
              <div
                key={expense.id}
                className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
              >
                <div>
                  <p className="font-medium text-gray-900">{expense.description}</p>
                  <p className="text-sm text-gray-500">
                    {expense.vendor_name || expense.category} • {new Date(expense.expense_date).toLocaleDateString()}
                  </p>
                </div>
                <div className="text-right">
                  <p className="font-semibold text-gray-900">${expense.amount.toLocaleString()}</p>
                  {expense.is_tax_deductible && (
                    <span className="text-xs text-green-600">Tax Deductible</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-center text-gray-500 py-8">
            No expenses recorded yet.
          </p>
        )}
      </div>
    </div>
  )
}
