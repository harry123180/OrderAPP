<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { customerAPI } from '../../api'

const { t } = useI18n()
const route = useRoute()

const order = ref(null)
const loading = ref(true)

onMounted(async () => {
  try {
    const response = await customerAPI.getOrder(route.params.orderId)
    order.value = response.data.order
  } finally {
    loading.value = false
  }
})

const addMoreItems = () => {
  window.location.href = `/customer/menu?table=${order.value.table_number}`
}
</script>

<template>
  <div class="confirm-page">
    <div v-if="loading" class="loading">
      {{ t('common.loading') }}
    </div>

    <div v-else-if="order" class="confirm-content">
      <div class="success-icon">✓</div>

      <h2>{{ t('customer.orderSubmitted') }}</h2>

      <div class="order-number">
        {{ t('customer.orderNumber') }}: #{{ order.id }}
      </div>

      <div class="order-details card">
        <div class="detail-row">
          <span>{{ t('customer.tableNumber') }}</span>
          <span>{{ order.table_number }}</span>
        </div>

        <div class="items-section">
          <h4>{{ t('customer.items') }}</h4>
          <div v-for="item in order.items" :key="item.id" class="order-item">
            <span class="item-name">{{ item.menu_item_name }}</span>
            <span class="item-qty">x {{ item.quantity }}</span>
            <span class="item-price">${{ item.subtotal.toFixed(0) }}</span>
          </div>
        </div>

        <div class="total-row">
          <span>{{ t('pos.total') }}</span>
          <span class="total-amount">${{ order.total_amount.toFixed(0) }}</span>
        </div>
      </div>

      <p class="info-text">
        Please wait for your order to be prepared.
      </p>

      <button class="btn btn-primary btn-lg" @click="addMoreItems">
        Order More
      </button>
    </div>
  </div>
</template>

<style scoped>
.confirm-page {
  max-width: 500px;
  margin: 0 auto;
  text-align: center;
}

.confirm-content {
  padding: 24px 0;
}

.success-icon {
  width: 80px;
  height: 80px;
  background: var(--success);
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 40px;
  margin: 0 auto 24px;
}

h2 {
  margin-bottom: 8px;
}

.order-number {
  color: var(--text-secondary);
  font-size: 18px;
  margin-bottom: 24px;
}

.order-details {
  text-align: left;
  margin-bottom: 24px;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  padding-bottom: 16px;
  margin-bottom: 16px;
  border-bottom: 1px solid var(--border);
}

.items-section h4 {
  margin-bottom: 12px;
  color: var(--text-secondary);
}

.order-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
}

.item-name {
  flex: 1;
}

.item-qty {
  color: var(--text-secondary);
  margin: 0 16px;
}

.item-price {
  font-weight: 500;
}

.total-row {
  display: flex;
  justify-content: space-between;
  padding-top: 16px;
  margin-top: 16px;
  border-top: 2px solid var(--border);
  font-size: 18px;
  font-weight: 600;
}

.total-amount {
  color: var(--primary);
  font-size: 24px;
}

.info-text {
  color: var(--text-secondary);
  margin-bottom: 24px;
}
</style>
