import axios from 'axios'

// Create axios instance
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:5000/api',
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Auth API
export const authAPI = {
  getEmployees: () => api.get('/auth/employees'),
  login: (employeeId) => api.post('/auth/login', { employee_id: employeeId }),
  logout: () => api.post('/auth/logout'),
  getCurrentUser: () => api.get('/auth/me')
}

// Admin API
export const adminAPI = {
  // Employees
  getEmployees: (includeInactive = false) => api.get('/admin/employees', { params: { include_inactive: includeInactive } }),
  createEmployee: (data) => api.post('/admin/employees', data),
  updateEmployee: (id, data) => api.put(`/admin/employees/${id}`, data),
  archiveEmployee: (id) => api.put(`/admin/employees/${id}/archive`),

  // Tables
  getTables: () => api.get('/admin/tables'),
  createTable: (tableNumber) => api.post('/admin/tables', { table_number: tableNumber }),
  deleteTable: (id) => api.delete(`/admin/tables/${id}`),
  createTablesBatch: (count, startFrom = 1) => api.post('/admin/tables/batch', { count, start_from: startFrom }),

  // Menu
  getMenu: () => api.get('/admin/menu'),
  createMenuItem: (data) => api.post('/admin/menu', data),
  updateMenuItem: (id, data) => api.put(`/admin/menu/${id}`, data),
  deleteMenuItem: (id) => api.delete(`/admin/menu/${id}`),

  // QR Code
  getQRCodeUrl: (tableId) => `${api.defaults.baseURL}/admin/qrcode/${tableId}`,
  downloadQRCode: (tableId) => `${api.defaults.baseURL}/admin/qrcode/${tableId}/download`,

  // Reports
  getDailyReport: (date) => api.get('/admin/reports/daily', { params: { date } }),
  getMonthlyReport: (year, month) => api.get('/admin/reports/monthly', { params: { year, month } }),

  // Schedules
  getSchedules: (start, end) => api.get('/admin/schedules', { params: { start, end } }),
  createSchedule: (data) => api.post('/admin/schedules', data),
  deleteSchedule: (id) => api.delete(`/admin/schedules/${id}`),

  // Business Hours
  getBusinessHours: () => api.get('/admin/business-hours'),
  updateBusinessHours: (data) => api.post('/admin/business-hours', data),

  // Salary
  getSalaryReport: (year, month) => api.get(`/admin/salary/${year}/${month}`),
  getEmployeeSalary: (employeeId, year, month) => api.get(`/admin/salary/${employeeId}/${year}/${month}`)
}

// POS API
export const posAPI = {
  getTablesStatus: () => api.get('/pos/tables/status'),
  getTableOrders: (tableId) => api.get(`/pos/orders/${tableId}`),
  checkout: (orderId, paidAmount) => api.post('/pos/checkout', { order_id: orderId, paid_amount: paidAmount }),
  cancelOrder: (orderId) => api.post(`/pos/orders/${orderId}/cancel`),
  addOrderItem: (orderId, menuItemId, quantity = 1) => api.post(`/pos/orders/${orderId}/items`, { menu_item_id: menuItemId, quantity }),
  removeOrderItem: (orderId, itemId) => api.delete(`/pos/orders/${orderId}/items/${itemId}`),
  getQuickChange: (total) => api.post('/pos/quick-change', { total })
}

// Customer API
export const customerAPI = {
  getMenu: () => api.get('/customer/menu'),
  createOrder: (tableNumber, items) => api.post('/customer/orders', { table_number: tableNumber, items }),
  getOrder: (orderId) => api.get(`/customer/orders/${orderId}`),
  getTableOrder: (tableNumber) => api.get(`/customer/table/${tableNumber}/order`),
  addToOrder: (orderId, items) => api.post(`/customer/orders/${orderId}/items`, { items })
}

// Employee API
export const employeeAPI = {
  clockIn: () => api.post('/employee/clock-in'),
  clockOut: () => api.post('/employee/clock-out'),
  getClockStatus: () => api.get('/employee/status'),
  getMyHours: (year, month) => api.get('/employee/my-hours', { params: { year, month } }),
  getMySchedule: () => api.get('/employee/my-schedule'),
  getMyMonthlySchedule: (year, month) => api.get('/employee/my-schedule/month', { params: { year, month } })
}

export default api
