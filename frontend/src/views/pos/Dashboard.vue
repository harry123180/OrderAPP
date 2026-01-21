<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { posAPI } from '../../api'

const { t } = useI18n()
const router = useRouter()

const tables = ref([])
const loading = ref(true)
let refreshInterval = null

onMounted(async () => {
  await fetchTables()
  // Refresh every 10 seconds
  refreshInterval = setInterval(fetchTables, 10000)
})

onUnmounted(() => {
  if (refreshInterval) {
    clearInterval(refreshInterval)
  }
})

const fetchTables = async () => {
  try {
    const response = await posAPI.getTablesStatus()
    tables.value = response.data.tables
  } finally {
    loading.value = false
  }
}

const selectTable = (table) => {
  if (table.has_order) {
    router.push(`/pos/checkout/${table.id}`)
  }
}

const formatTime = (isoString) => {
  if (!isoString) return ''
  const date = new Date(isoString)
  return date.toLocaleTimeString('zh-TW', { hour: '2-digit', minute: '2-digit' })
}

const getTimeSince = (isoString) => {
  if (!isoString) return ''
  const start = new Date(isoString)
  const now = new Date()
  const diffMs = now - start
  const diffMins = Math.floor(diffMs / 60000)
  if (diffMins < 60) {
    return `${diffMins} min`
  }
  const hours = Math.floor(diffMins / 60)
  const mins = diffMins % 60
  return `${hours}h ${mins}m`
}
</script>

<template>
  <div class="pos-dashboard">
    <h2 class="page-title">{{ t('pos.tableStatus') }}</h2>

    <div v-if="loading" class="loading">
      {{ t('common.loading') }}
    </div>

    <div v-else class="tables-grid">
      <div
        v-for="table in tables"
        :key="table.id"
        class="table-card"
        :class="{ 'has-order': table.has_order }"
        @click="selectTable(table)"
      >
        <div class="table-number">{{ table.table_number }}</div>
        <div class="table-status">
          <span v-if="table.has_order" class="badge badge-warning">
            {{ t('pos.hasOrder') }}
          </span>
          <span v-else class="badge badge-success">
            {{ t('pos.noOrder') }}
          </span>
        </div>

        <div v-if="table.has_order" class="order-info">
          <div class="order-amount">${{ table.order_amount.toFixed(0) }}</div>
          <div class="order-items">{{ table.item_count }} {{ t('customer.items') }}</div>
          <div class="order-time">{{ getTimeSince(table.order_time) }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.pos-dashboard {
  max-width: 1200px;
  margin: 0 auto;
}

.page-title {
  margin-bottom: 24px;
}

.tables-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 16px;
}

.table-card {
  background: var(--surface);
  border: 2px solid var(--border);
  border-radius: 12px;
  padding: 20px;
  text-align: center;
  transition: all 0.2s;
}

.table-card.has-order {
  border-color: var(--warning);
  cursor: pointer;
}

.table-card.has-order:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px var(--shadow);
}

.table-number {
  font-size: 2rem;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.table-status {
  margin-bottom: 12px;
}

.order-info {
  padding-top: 12px;
  border-top: 1px solid var(--border);
}

.order-amount {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--primary);
}

.order-items {
  color: var(--text-secondary);
  font-size: 14px;
  margin: 4px 0;
}

.order-time {
  color: var(--text-secondary);
  font-size: 12px;
}
</style>
