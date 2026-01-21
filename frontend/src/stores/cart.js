import { defineStore } from 'pinia'

export const useCartStore = defineStore('cart', {
  state: () => ({
    items: [],
    tableNumber: null
  }),

  getters: {
    totalItems: (state) => state.items.reduce((sum, item) => sum + item.quantity, 0),
    totalAmount: (state) => state.items.reduce((sum, item) => sum + (item.price * item.quantity), 0),
    isEmpty: (state) => state.items.length === 0
  },

  actions: {
    setTableNumber(number) {
      this.tableNumber = number
    },

    addItem(menuItem) {
      const existing = this.items.find(item => item.menu_item_id === menuItem.id)
      if (existing) {
        existing.quantity++
      } else {
        this.items.push({
          menu_item_id: menuItem.id,
          name: menuItem.name,
          price: menuItem.price,
          quantity: 1
        })
      }
    },

    removeItem(menuItemId) {
      const index = this.items.findIndex(item => item.menu_item_id === menuItemId)
      if (index !== -1) {
        this.items.splice(index, 1)
      }
    },

    updateQuantity(menuItemId, quantity) {
      const item = this.items.find(item => item.menu_item_id === menuItemId)
      if (item) {
        if (quantity <= 0) {
          this.removeItem(menuItemId)
        } else {
          item.quantity = quantity
        }
      }
    },

    incrementQuantity(menuItemId) {
      const item = this.items.find(item => item.menu_item_id === menuItemId)
      if (item) {
        item.quantity++
      }
    },

    decrementQuantity(menuItemId) {
      const item = this.items.find(item => item.menu_item_id === menuItemId)
      if (item) {
        if (item.quantity <= 1) {
          this.removeItem(menuItemId)
        } else {
          item.quantity--
        }
      }
    },

    clear() {
      this.items = []
    },

    getOrderItems() {
      return this.items.map(item => ({
        menu_item_id: item.menu_item_id,
        quantity: item.quantity
      }))
    }
  }
})
