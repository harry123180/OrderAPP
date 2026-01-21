<script setup>
import { ref, onMounted, watch, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { employeeAPI } from '../../api'

const { t } = useI18n()

const today = new Date()
const selectedYear = ref(today.getFullYear())
const selectedMonth = ref(today.getMonth() + 1)
const hoursData = ref(null)
const loading = ref(true)

onMounted(async () => {
  await fetchHours()
})

watch([selectedYear, selectedMonth], async () => {
  await fetchHours()
})

const fetchHours = async () => {
  loading.value = true
  try {
    const response = await employeeAPI.getMyHours(selectedYear.value, selectedMonth.value)
    hoursData.value = response.data
  } catch (error) {
    console.error('Failed to fetch hours:', error)
  } finally {
    loading.value = false
  }
}

const months = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December'
]

const years = computed(() => {
  const current = new Date().getFullYear()
  return [current - 1, current, current + 1]
})

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-TW')
}

const formatTime = (isoStr) => {
  if (!isoStr) return '-'
  return new Date(isoStr).toLocaleTimeString('zh-TW', { hour: '2-digit', minute: '2-digit' })
}
</script>

<template>
  <div class="my-hours">
    <div class="page-header">
      <h2>{{ t('employee.myHours') }}</h2>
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

    <div v-else-if="hoursData">
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">{{ t('employee.totalHours') }}</div>
          <div class="stat-value">{{ hoursData.total_hours }} h</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Days Worked</div>
          <div class="stat-value">{{ hoursData.total_days }}</div>
        </div>
        <div class="stat-card highlight">
          <div class="stat-label">{{ t('employee.estimatedSalary') }}</div>
          <div class="stat-value">${{ hoursData.estimated_salary.toFixed(0) }}</div>
        </div>
      </div>

      <div class="card">
        <h3>{{ t('employee.thisMonth') }}</h3>
        <table class="table">
          <thead>
            <tr>
              <th>{{ t('employee.date') }}</th>
              <th>{{ t('employee.clockIn') }}</th>
              <th>{{ t('employee.clockOut') }}</th>
              <th>{{ t('employee.hoursWorked') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="record in hoursData.records" :key="record.id">
              <td>{{ formatDate(record.date) }}</td>
              <td>{{ formatTime(record.clock_in) }}</td>
              <td>{{ formatTime(record.clock_out) }}</td>
              <td>{{ record.hours ? record.hours + ' h' : '-' }}</td>
            </tr>
          </tbody>
        </table>

        <div v-if="hoursData.records.length === 0" class="empty-state">
          {{ t('common.noData') }}
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.my-hours {
  max-width: 800px;
  margin: 0 auto;
}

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
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: var(--surface);
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 1px 3px var(--shadow);
}

.stat-card.highlight {
  background: var(--primary);
  color: white;
}

.stat-label {
  color: var(--text-secondary);
  font-size: 14px;
  margin-bottom: 8px;
}

.stat-card.highlight .stat-label {
  color: rgba(255, 255, 255, 0.8);
}

.stat-value {
  font-size: 1.5rem;
  font-weight: 700;
}

.card h3 {
  margin-bottom: 16px;
}
</style>
