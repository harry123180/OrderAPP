import { defineStore } from 'pinia'
import { authAPI } from '../api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    employee: null,
    isAuthenticated: false,
    loading: false
  }),

  getters: {
    isOwner: (state) => state.employee?.role === 'owner',
    isStaff: (state) => state.employee?.role === 'staff',
    employeeName: (state) => state.employee?.name || ''
  },

  actions: {
    async login(employeeId) {
      this.loading = true
      try {
        const response = await authAPI.login(employeeId)
        this.employee = response.data.employee
        this.isAuthenticated = true
        return response.data
      } finally {
        this.loading = false
      }
    },

    async logout() {
      try {
        await authAPI.logout()
      } finally {
        this.employee = null
        this.isAuthenticated = false
      }
    },

    async checkAuth() {
      try {
        const response = await authAPI.getCurrentUser()
        this.employee = response.data.employee
        this.isAuthenticated = true
        return true
      } catch {
        this.employee = null
        this.isAuthenticated = false
        return false
      }
    }
  }
})
