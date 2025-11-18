import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// Auth
export const authApi = {
  login: (email: string, password: string) =>
    api.post('/auth/login', new URLSearchParams({ username: email, password }), {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    }),
  register: (data: { email: string; password: string; full_name?: string }) =>
    api.post('/auth/register', data),
}

// Dashboard
export const dashboardApi = {
  getSummary: (periodDays = 30) =>
    api.get(`/dashboard/summary?period_days=${periodDays}`),
  getBreakdown: (periodDays = 30) =>
    api.get(`/dashboard/revenue-breakdown?period_days=${periodDays}`),
  getTrends: (periodDays = 90) =>
    api.get(`/dashboard/trends?period_days=${periodDays}`),
  getTopContent: (limit = 10, periodDays = 30) =>
    api.get(`/dashboard/top-content?limit=${limit}&period_days=${periodDays}`),
}

// Revenue
export const revenueApi = {
  list: (params?: { platform?: string; start_date?: string; end_date?: string }) =>
    api.get('/revenue', { params }),
  create: (data: any) => api.post('/revenue', data),
  update: (id: number, data: any) => api.put(`/revenue/${id}`, data),
  delete: (id: number) => api.delete(`/revenue/${id}`),
  syncYouTube: () => api.post('/revenue/sync/youtube'),
  syncTikTok: () => api.post('/revenue/sync/tiktok'),
}

// Sponsorships
export const sponsorshipsApi = {
  list: (params?: { status?: string; brand_name?: string }) =>
    api.get('/sponsorships', { params }),
  get: (id: number) => api.get(`/sponsorships/${id}`),
  create: (data: any) => api.post('/sponsorships', data),
  update: (id: number, data: any) => api.put(`/sponsorships/${id}`, data),
  delete: (id: number) => api.delete(`/sponsorships/${id}`),
  addDeliverable: (dealId: number, data: any) =>
    api.post(`/sponsorships/${dealId}/deliverables`, data),
  completeDeliverable: (id: number, data?: any) =>
    api.put(`/sponsorships/deliverables/${id}/complete`, data),
  addPayment: (dealId: number, data: any) =>
    api.post(`/sponsorships/${dealId}/payments`, data),
  recordPayment: (id: number) =>
    api.put(`/sponsorships/payments/${id}/received`),
  getBrandHistory: (brandName: string) =>
    api.get(`/sponsorships/brand/${brandName}/history`),
  calculateRate: (params: any) =>
    api.get('/sponsorships/calculate-rate', { params }),
}

// Affiliates
export const affiliatesApi = {
  listPrograms: () => api.get('/affiliates/programs'),
  createProgram: (data: any) => api.post('/affiliates/programs', data),
  syncProgram: (id: number) => api.post(`/affiliates/programs/${id}/sync`),
  listLinks: (params?: { program_id?: number }) =>
    api.get('/affiliates/links', { params }),
  createLink: (data: any) => api.post('/affiliates/links', data),
  getLinkPerformance: (id: number) =>
    api.get(`/affiliates/links/${id}/performance`),
  getSummary: () => api.get('/affiliates/summary'),
  getProductRanking: (limit = 20) =>
    api.get(`/affiliates/products/ranking?limit=${limit}`),
}

// Merchandise
export const merchandiseApi = {
  listProducts: (params?: { store_platform?: string }) =>
    api.get('/merchandise/products', { params }),
  createProduct: (data: any) => api.post('/merchandise/products', data),
  recordSale: (data: any) => api.post('/merchandise/sales', data),
  getProductPerformance: (id: number, periodDays = 30) =>
    api.get(`/merchandise/products/${id}/performance?period_days=${periodDays}`),
  getProfitAnalysis: (periodDays = 30) =>
    api.get(`/merchandise/analytics/profit?period_days=${periodDays}`),
  getGeographicSales: (periodDays = 30) =>
    api.get(`/merchandise/analytics/geographic?period_days=${periodDays}`),
}

// Memberships
export const membershipsApi = {
  list: () => api.get('/memberships'),
  create: (data: any) => api.post('/memberships', data),
  get: (id: number) => api.get(`/memberships/${id}`),
  addTier: (membershipId: number, data: any) =>
    api.post(`/memberships/${membershipId}/tiers`, data),
  getAnalytics: (id: number) => api.get(`/memberships/${id}/analytics`),
  getChurn: (id: number) => api.get(`/memberships/${id}/churn`),
  getLTV: (id: number) => api.get(`/memberships/${id}/ltv`),
  sync: (id: number) => api.post(`/memberships/${id}/sync`),
}

// Financial
export const financialApi = {
  listExpenses: (params?: { category?: string; start_date?: string; end_date?: string }) =>
    api.get('/financial/expenses', { params }),
  createExpense: (data: any) => api.post('/financial/expenses', data),
  deleteExpense: (id: number) => api.delete(`/financial/expenses/${id}`),
  listInvoices: (params?: { status?: string }) =>
    api.get('/financial/invoices', { params }),
  createInvoice: (data: any) => api.post('/financial/invoices', data),
  updateInvoiceStatus: (id: number, status: string) =>
    api.put(`/financial/invoices/${id}/status?status=${status}`),
  getProfitLoss: (startDate: string, endDate: string) =>
    api.get(`/financial/profit-loss?start_date=${startDate}&end_date=${endDate}`),
  getTaxSummary: (year: number) =>
    api.get(`/financial/tax-summary?year=${year}`),
  getCashFlow: (periodMonths = 6) =>
    api.get(`/financial/cash-flow?period_months=${periodMonths}`),
  generateForecast: (type: string, periods = 3) =>
    api.get(`/financial/forecasts/generate?forecast_type=${type}&periods_ahead=${periods}`),
  exportCSV: (startDate: string, endDate: string) =>
    api.get(`/financial/export/csv?start_date=${startDate}&end_date=${endDate}`),
}

export default api
