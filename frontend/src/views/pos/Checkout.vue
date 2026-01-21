<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { posAPI, adminAPI } from '../../api'

const { t } = useI18n()
const router = useRouter()
const route = useRoute()

const tableId = computed(() => route.params.tableId)
const tableData = ref(null)
const orderData = ref(null)
const loading = ref(true)
const paidAmount = ref(0)
const showSuccess = ref(false)
const changeAmount = ref(0)

// Menu items for adding
const menuItems = ref([])
const showAddModal = ref(false)

onMounted(async () => {
  await fetchOrder()
  await fetchMenu()
})

const fetchOrder = async () => {
  try {
    const response = await posAPI.getTableOrders(tableId.value)
    tableData.value = response.data.table
    orderData.value = response.data.order
    if (orderData.value) {
      paidAmount.value = Math.ceil(orderData.value.total_amount)
    }
  } finally {
    loading.value = false
  }
}

const fetchMenu = async () => {
  try {
    const response = await adminAPI.getMenu()
    menuItems.value = response.data.items
  } catch (error) {
    console.error('Failed to fetch menu:', error)
  }
}

const quickAmounts = computed(() => {
  if (!orderData.value) return []
  const total = orderData.value.total_amount
  const amounts = [100, 500, 1000]
  return amounts.filter(a => a >= total).map(a => ({
    amount: a,
    change: a - total
  }))
})

const handleCheckout = async () => {
  if (paidAmount.value < orderData.value.total_amount) {
    alert('Paid amount is less than total')
    return
  }

  try {
    const response = await posAPI.checkout(orderData.value.id, paidAmount.value)
    changeAmount.value = response.data.change
    showSuccess.value = true
  } catch (error) {
    alert(error.response?.data?.error || 'Checkout failed')
  }
}

const handleCancel = async () => {
  if (confirm('Are you sure you want to cancel this order?')) {
    try {
      await posAPI.cancelOrder(orderData.value.id)
      router.push('/pos/dashboard')
    } catch (error) {
      alert(error.response?.data?.error || 'Cancel failed')
    }
  }
}

const handleAddItem = async (item) => {
  try {
    await posAPI.addOrderItem(orderData.value.id, item.id, 1)
    await fetchOrder()
    showAddModal.value = false
  } catch (error) {
    alert(error.response?.data?.error || 'Failed to add item')
  }
}

const handleRemoveItem = async (itemId) => {
  try {
    await posAPI.removeOrderItem(orderData.value.id, itemId)
    await fetchOrder()
  } catch (error) {
    alert(error.response?.data?.error || 'Failed to remove item')
  }
}

const goBack = () => {
  router.push('/pos/dashboard')
}

const closeDone = () => {
  showSuccess.value = false
  router.push('/pos/dashboard')
}
</script>

<template>
  <div class="checkout-page">
    <button class="btn btn-secondary mb-4" @click="goBack">
      {{ t('common.back') }}
    </button>

    <div v-if="loading" class="loading">
      {{ t('common.loading') }}
    </div>

    <div v-else-if="!orderData" class="empty-state">
      <p>No order for this table</p>
      <button class="btn btn-primary mt-4" @click="goBack">
        {{ t('common.back') }}
      </button>
    </div>

    <div v-else class="checkout-container">
      <div class="order-section">
        <div class="card">
          <div class="card-header flex justify-between items-center">
            <h3>Table {{ tableData?.table_number }} - Order #{{ orderData.id }}</h3>
            <button class="btn btn-sm btn-secondary" @click="showAddModal = true">
              + {{ t('common.add') }}
            </button>
          </div>

          <div class="order-items">
            <div v-for="item in orderData.items" :key="item.id" class="order-item">
              <div class="item-info">
                <span class="item-name">{{ item.menu_item_name }}</span>
                <span class="item-qty">x {{ item.quantity }}</span>
              </div>
              <div class="item-actions">
                <span class="item-price">${{ item.subtotal.toFixed(0) }}</span>
                <button class="btn-remove" @click="handleRemoveItem(item.id)">×</button>
              </div>
            </div>
          </div>

          <div class="order-total">
            <span>{{ t('pos.total') }}</span>
            <span class="total-amount">${{ orderData.total_amount.toFixed(0) }}</span>
          </div>
        </div>
      </div>

      <div class="payment-section">
        <div class="card">
          <h3 class="mb-4">{{ t('pos.checkout') }}</h3>

          <div class="quick-amounts">
            <button
              v-for="qa in quickAmounts"
              :key="qa.amount"
              class="quick-btn"
              :class="{ active: paidAmount === qa.amount }"
              @click="paidAmount = qa.amount"
            >
              ${{ qa.amount }}
              <small v-if="qa.change > 0">{{ t('pos.change') }}: ${{ qa.change.toFixed(0) }}</small>
            </button>
          </div>

          <div class="form-group">
            <label class="form-label">{{ t('pos.paidAmount') }}</label>
            <input
              type="number"
              class="form-input"
              v-model.number="paidAmount"
              min="0"
            />
          </div>

          <div class="change-display" v-if="paidAmount >= orderData.total_amount">
            <span>{{ t('pos.change') }}:</span>
            <span class="change-amount">${{ (paidAmount - orderData.total_amount).toFixed(0) }}</span>
          </div>

          <div class="action-buttons">
            <button class="btn btn-success btn-lg" @click="handleCheckout">
              {{ t('pos.checkout') }}
            </button>
            <button class="btn btn-danger" @click="handleCancel">
              {{ t('common.cancel') }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Add Item Modal -->
    <div v-if="showAddModal" class="modal-overlay" @click.self="showAddModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>{{ t('common.add') }}</h3>
          <button class="modal-close" @click="showAddModal = false">×</button>
        </div>
        <div class="menu-grid">
          <button
            v-for="item in menuItems"
            :key="item.id"
            class="menu-item-btn"
            @click="handleAddItem(item)"
          >
            <span class="item-name">{{ item.name }}</span>
            <span class="item-price">${{ item.price }}</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Success Modal -->
    <div v-if="showSuccess" class="modal-overlay">
      <div class="modal text-center">
        <div class="success-icon">✓</div>
        <h2>{{ t('common.success') }}</h2>
        <p class="mt-4">{{ t('pos.change') }}: <strong>${{ changeAmount.toFixed(0) }}</strong></p>
        <button class="btn btn-primary btn-lg mt-4" @click="closeDone">
          {{ t('common.confirm') }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.checkout-page {
  max-width: 1000px;
  margin: 0 auto;
}

.checkout-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

@media (max-width: 768px) {
  .checkout-container {
    grid-template-columns: 1fr;
  }
}

.order-items {
  max-height: 400px;
  overflow-y: auto;
}

.order-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid var(--border);
}

.item-info {
  display: flex;
  gap: 12px;
}

.item-name {
  font-weight: 500;
}

.item-qty {
  color: var(--text-secondary);
}

.item-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.item-price {
  font-weight: 600;
}

.btn-remove {
  width: 24px;
  height: 24px;
  border: none;
  background: var(--danger-light);
  color: var(--danger);
  border-radius: 50%;
  cursor: pointer;
  font-size: 16px;
  line-height: 1;
}

.order-total {
  display: flex;
  justify-content: space-between;
  padding-top: 16px;
  margin-top: 16px;
  border-top: 2px solid var(--border);
  font-size: 1.25rem;
  font-weight: 600;
}

.total-amount {
  color: var(--primary);
  font-size: 1.5rem;
}

.quick-amounts {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 24px;
}

.quick-btn {
  padding: 16px;
  border: 2px solid var(--border);
  border-radius: 8px;
  background: var(--surface);
  cursor: pointer;
  font-size: 18px;
  font-weight: 600;
  transition: all 0.2s;
}

.quick-btn small {
  display: block;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
  margin-top: 4px;
}

.quick-btn:hover {
  border-color: var(--primary);
}

.quick-btn.active {
  border-color: var(--primary);
  background: var(--primary);
  color: white;
}

.quick-btn.active small {
  color: rgba(255, 255, 255, 0.8);
}

.change-display {
  display: flex;
  justify-content: space-between;
  padding: 16px;
  background: var(--success-light);
  border-radius: 8px;
  margin-bottom: 24px;
  font-size: 1.25rem;
}

.change-amount {
  font-weight: 700;
  color: var(--success);
  font-size: 1.5rem;
}

.action-buttons {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.menu-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
  max-height: 400px;
  overflow-y: auto;
}

.menu-item-btn {
  display: flex;
  flex-direction: column;
  padding: 16px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface);
  cursor: pointer;
  text-align: left;
}

.menu-item-btn:hover {
  border-color: var(--primary);
  background: var(--background);
}

.menu-item-btn .item-name {
  font-weight: 500;
  margin-bottom: 4px;
}

.menu-item-btn .item-price {
  color: var(--primary);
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
</style>
