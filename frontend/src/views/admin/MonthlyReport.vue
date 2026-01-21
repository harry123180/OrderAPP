<script setup>
import { ref, onMounted, watch, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { adminAPI } from '../../api'

const { t } = useI18n()

const today = new Date()
const selectedYear = ref(today.getFullYear())
const selectedMonth = ref(today.getMonth() + 1)
const report = ref(null)
const loading = ref(true)

onMounted(async () => {
  await fetchReport()
})

watch([selectedYear, selectedMonth], async () => {
  await fetchReport()
})

const fetchReport = async () => {
  loading.value = true
  try {
    const response = await adminAPI.getMonthlyReport(selectedYear.value, selectedMonth.value)
    report.value = response.data
  } finally {
    loading.value = false
  }
}

const daysInMonth = computed(() => {
  return new Date(selectedYear.value, selectedMonth.value, 0).getDate()
})

const calendarDays = computed(() => {
  if (!report.value) return []

  const days = []
  const firstDay = new Date(selectedYear.value, selectedMonth.value - 1, 1).getDay()

  // Empty cells for days before the first
  for (let i = 0; i < firstDay; i++) {
    days.push({ day: null })
  }

  // Days of the month
  for (let day = 1; day <= daysInMonth.value; day++) {
    const data = report.value.daily_data[day] || { orders: 0, revenue: 0 }
    days.push({
      day,
      orders: data.orders,
      revenue: data.revenue,
      intensity: data.revenue > 0 ? Math.min(data.revenue / 10000, 1) : 0
    })
  }

  return days
})

const months = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December'
]

const years = computed(() => {
  const current = new Date().getFullYear()
  return [current - 2, current - 1, current, current + 1]
})
</script>

<template>
  <div class="monthly-report">
    <div class="page-header">
      <h2>{{ t('admin.report.monthlyTitle') }}</h2>
      <div class="date-selectors">
        <select class="form-select" v-model="selectedYear">
          <option v-for="year in years" :key="year" :value="year">{{ year }}</option>
        </select>
        <select class="form-select" v-model="selectedMonth">
          <option v-for="(month, index) in months" :key="index" :value="index + 1">{{ month }}</option>
        </select>
      </div>
    </div>

    <div v-if="loading" class="loading">
      {{ t('common.loading') }}
    </div>

    <div v-else-if="report">
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">{{ t('admin.report.totalRevenue') }}</div>
          <div class="stat-value">${{ report.total_revenue.toFixed(0) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('admin.report.totalOrders') }}</div>
          <div class="stat-value">{{ report.total_orders }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('admin.report.avgOrderValue') }}</div>
          <div class="stat-value">${{ report.average_order_value.toFixed(0) }}</div>
        </div>
      </div>

      <div class="calendar-section card">
        <h3>Revenue Heatmap</h3>
        <div class="calendar-header">
          <span>Sun</span>
          <span>Mon</span>
          <span>Tue</span>
          <span>Wed</span>
          <span>Thu</span>
          <span>Fri</span>
          <span>Sat</span>
        </div>
        <div class="calendar-grid">
          <div
            v-for="(cell, index) in calendarDays"
            :key="index"
            class="calendar-cell"
            :class="{ empty: !cell.day, 'has-data': cell.revenue > 0 }"
            :style="cell.day && cell.intensity > 0 ? { backgroundColor: `rgba(37, 99, 235, ${0.2 + cell.intensity * 0.6})` } : {}"
          >
            <span v-if="cell.day" class="day-number">{{ cell.day }}</span>
            <span v-if="cell.day && cell.revenue > 0" class="day-revenue">${{ cell.revenue.toFixed(0) }}</span>
          </div>
        </div>
      </div>

      <div class="categories card">
        <h3>Category Breakdown</h3>
        <div v-if="report.category_breakdown.length === 0" class="empty-state">
          {{ t('common.noData') }}
        </div>
        <div v-else class="category-list">
          <div v-for="cat in report.category_breakdown" :key="cat.category" class="category-item">
            <div class="category-info">
              <span class="category-name">{{ cat.category }}</span>
              <span class="category-qty">{{ cat.quantity }} items</span>
            </div>
            <span class="category-revenue">${{ cat.revenue.toFixed(0) }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 16px;
}

.date-selectors {
  display: flex;
  gap: 12px;
}

.date-selectors .form-select {
  width: auto;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: var(--surface);
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 1px 3px var(--shadow);
}

.stat-label {
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  color: var(--primary);
}

.calendar-section {
  margin-bottom: 24px;
}

.calendar-section h3 {
  margin-bottom: 16px;
}

.calendar-header {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px;
  margin-bottom: 8px;
  text-align: center;
  font-weight: 600;
  color: var(--text-secondary);
  font-size: 14px;
}

.calendar-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px;
}

.calendar-cell {
  aspect-ratio: 1;
  padding: 8px;
  border-radius: 8px;
  background: var(--background);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60px;
}

.calendar-cell.empty {
  background: transparent;
}

.calendar-cell.has-data {
  color: white;
}

.day-number {
  font-weight: 600;
  font-size: 14px;
}

.day-revenue {
  font-size: 11px;
  margin-top: 2px;
}

.categories h3 {
  margin-bottom: 16px;
}

.category-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.category-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: var(--background);
  border-radius: 8px;
}

.category-name {
  font-weight: 600;
}

.category-qty {
  color: var(--text-secondary);
  font-size: 14px;
  margin-left: 8px;
}

.category-revenue {
  font-weight: 700;
  color: var(--primary);
}
</style>
