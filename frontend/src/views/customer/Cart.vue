<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { customerAPI } from '../../api'
import { useCartStore } from '../../stores/cart'

const { t } = useI18n()
const router = useRouter()
const cartStore = useCartStore()

const submitting = ref(false)

const incrementItem = (itemId) => {
  cartStore.incrementQuantity(itemId)
}

const decrementItem = (itemId) => {
  cartStore.decrementQuantity(itemId)
}

const submitOrder = async () => {
  if (cartStore.isEmpty) {
    alert('Cart is empty')
    return
  }

  if (!cartStore.tableNumber) {
    alert('No table number. Please scan QR code again.')
    return
  }

  submitting.value = true
  try {
    const response = await customerAPI.createOrder(
      cartStore.tableNumber,
      cartStore.getOrderItems()
    )

    const orderId = response.data.order.id
    cartStore.clear()
    router.push(`/customer/confirm/${orderId}`)
  } catch (error) {
    alert(error.response?.data?.error || 'Failed to submit order')
  } finally {
    submitting.value = false
  }
}

const goBack = () => {
  router.push('/customer/menu')
}
</script>

<template>
  <div class="cart-page">
    <button class="back-btn" @click="goBack">
      ← {{ t('common.back') }}
    </button>

    <h2 class="page-title">{{ t('customer.cart') }}</h2>

    <div v-if="cartStore.isEmpty" class="empty-state">
      <p>{{ t('common.noData') }}</p>
      <button class="btn btn-primary mt-4" @click="goBack">
        {{ t('customer.menu') }}
      </button>
    </div>

    <template v-else>
      <div class="cart-items">
        <div v-for="item in cartStore.items" :key="item.menu_item_id" class="cart-item">
          <div class="item-info">
            <div class="item-name">{{ item.name }}</div>
            <div class="item-price">${{ item.price }}</div>
          </div>
          <div class="item-controls">
            <button class="qty-btn" @click="decrementItem(item.menu_item_id)">−</button>
            <span class="qty-value">{{ item.quantity }}</span>
            <button class="qty-btn" @click="incrementItem(item.menu_item_id)">+</button>
          </div>
          <div class="item-subtotal">
            ${{ (item.price * item.quantity).toFixed(0) }}
          </div>
        </div>
      </div>

      <div class="cart-summary">
        <div class="summary-row">
          <span>{{ t('pos.total') }}</span>
          <span class="total-amount">${{ cartStore.totalAmount.toFixed(0) }}</span>
        </div>
      </div>

      <button
        class="btn btn-success btn-lg submit-btn"
        @click="submitOrder"
        :disabled="submitting"
      >
        {{ submitting ? t('common.loading') : t('customer.submitOrder') }}
      </button>
    </template>
  </div>
</template>

<style scoped>
.cart-page {
  max-width: 600px;
  margin: 0 auto;
  padding-bottom: 100px;
}

.back-btn {
  background: none;
  border: none;
  color: var(--primary);
  font-size: 16px;
  cursor: pointer;
  padding: 0;
  margin-bottom: 16px;
}

.page-title {
  margin-bottom: 24px;
}

.cart-items {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 24px;
}

.cart-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  background: var(--surface);
  border-radius: 12px;
  box-shadow: 0 1px 3px var(--shadow);
}

.item-info {
  flex: 1;
}

.item-name {
  font-weight: 600;
  margin-bottom: 4px;
}

.item-price {
  color: var(--text-secondary);
  font-size: 14px;
}

.item-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.qty-btn {
  width: 36px;
  height: 36px;
  border: 1px solid var(--border);
  background: var(--surface);
  border-radius: 50%;
  font-size: 20px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
}

.qty-btn:hover {
  background: var(--background);
}

.qty-value {
  font-size: 18px;
  font-weight: 600;
  min-width: 30px;
  text-align: center;
}

.item-subtotal {
  font-weight: 700;
  font-size: 18px;
  color: var(--primary);
  min-width: 60px;
  text-align: right;
}

.cart-summary {
  background: var(--surface);
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 24px;
}

.summary-row {
  display: flex;
  justify-content: space-between;
  font-size: 18px;
  font-weight: 600;
}

.total-amount {
  font-size: 24px;
  color: var(--primary);
}

.submit-btn {
  width: 100%;
}
</style>
