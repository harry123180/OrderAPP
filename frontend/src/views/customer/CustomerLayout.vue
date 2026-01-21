<script setup>
import { onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useCartStore } from '../../stores/cart'

const { t } = useI18n()
const route = useRoute()
const cartStore = useCartStore()

onMounted(() => {
  // Get table number from URL query
  const tableNumber = route.query.table
  if (tableNumber) {
    cartStore.setTableNumber(parseInt(tableNumber))
  }
})
</script>

<template>
  <div class="customer-layout">
    <header class="customer-header">
      <h1 class="logo">OrderApp</h1>
      <div class="table-info" v-if="cartStore.tableNumber">
        {{ t('customer.tableNumber') }} {{ cartStore.tableNumber }}
      </div>
    </header>

    <main class="customer-main">
      <router-view />
    </main>

    <footer class="customer-footer" v-if="!cartStore.isEmpty">
      <router-link to="/customer/cart" class="cart-bar">
        <span class="cart-count">{{ cartStore.totalItems }} {{ t('customer.items') }}</span>
        <span class="cart-action">{{ t('customer.viewCart') }}</span>
        <span class="cart-total">${{ cartStore.totalAmount.toFixed(0) }}</span>
      </router-link>
    </footer>
  </div>
</template>

<style scoped>
.customer-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--background);
}

.customer-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  z-index: 10;
}

.logo {
  font-size: 1.25rem;
  color: var(--primary);
  margin: 0;
}

.table-info {
  background: var(--primary);
  color: white;
  padding: 6px 16px;
  border-radius: 20px;
  font-weight: 500;
  font-size: 14px;
}

.customer-main {
  flex: 1;
  padding: 16px;
  padding-bottom: 100px;
}

.customer-footer {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 16px;
  background: var(--surface);
  border-top: 1px solid var(--border);
}

.cart-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 24px;
  background: var(--primary);
  color: white;
  border-radius: 12px;
  text-decoration: none;
  font-weight: 500;
}

.cart-count {
  background: rgba(255, 255, 255, 0.2);
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 14px;
}

.cart-action {
  font-size: 16px;
}

.cart-total {
  font-size: 18px;
  font-weight: 700;
}
</style>
