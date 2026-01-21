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
const selectedEmployee = ref(null)

onMounted(async () => {
  await fetchReport()
})

watch([selectedYear, selectedMonth], async () => {
  await fetchReport()
})

const fetchReport = async () => {
  loading.value = true
  try {
    const response = await adminAPI.getSalaryReport(selectedYear.value, selectedMonth.value)
    report.value = response.data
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
  return [current - 2, current - 1, current, current + 1]
})

const viewDetails = async (employee) => {
  try {
    const response = await adminAPI.getEmployeeSalary(
      employee.employee_id,
      selectedYear.value,
      selectedMonth.value
    )
    selectedEmployee.value = response.data
  } catch (error) {
    alert('Failed to load details')
  }
}

const closeDetails = () => {
  selectedEmployee.value = null
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-TW')
}

const formatTime = (isoStr) => {
  if (!isoStr) return ''
  return new Date(isoStr).toLocaleTimeString('zh-TW', { hour: '2-digit', minute: '2-digit' })
}
</script>

<template>
  <div class="salary-page">
    <div class="page-header">
      <h2>{{ t('admin.salary.title') }}</h2>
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
          <div class="stat-label">{{ t('admin.salary.totalHours') }}</div>
          <div class="stat-value">{{ report.total_hours }} h</div>
        </div>
        <div class="stat-card highlight">
          <div class="stat-label">Total Salary</div>
          <div class="stat-value">${{ report.total_salary.toFixed(0) }}</div>
        </div>
      </div>

      <div class="card">
        <table class="table">
          <thead>
            <tr>
              <th>{{ t('admin.employee.name') }}</th>
              <th>{{ t('admin.salary.totalHours') }}</th>
              <th>{{ t('admin.salary.hourlyWage') }}</th>
              <th>{{ t('admin.salary.grossSalary') }}</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="emp in report.employees" :key="emp.employee_id">
              <td>{{ emp.employee_name }}</td>
              <td>{{ emp.total_hours }} h</td>
              <td>${{ emp.hourly_wage }}</td>
              <td class="salary-amount">${{ emp.gross_salary.toFixed(0) }}</td>
              <td>
                <button class="btn btn-sm btn-secondary" @click="viewDetails(emp)">
                  Details
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Detail Modal -->
    <div v-if="selectedEmployee" class="modal-overlay" @click.self="closeDetails">
      <div class="modal modal-lg">
        <div class="modal-header">
          <h3>{{ selectedEmployee.employee_name }} - Salary Details</h3>
          <button class="modal-close" @click="closeDetails">×</button>
        </div>

        <div class="detail-summary">
          <div class="detail-item">
            <span class="detail-label">Period</span>
            <span>{{ selectedEmployee.period_start }} ~ {{ selectedEmployee.period_end }}</span>
          </div>
          <div class="detail-item">
            <span class="detail-label">Total Hours</span>
            <span>{{ selectedEmployee.total_hours }} h</span>
          </div>
          <div class="detail-item">
            <span class="detail-label">Hourly Wage</span>
            <span>${{ selectedEmployee.hourly_wage }}</span>
          </div>
          <div class="detail-item highlight">
            <span class="detail-label">Gross Salary</span>
            <span class="detail-value">${{ selectedEmployee.gross_salary.toFixed(0) }}</span>
          </div>
        </div>

        <h4>Daily Records</h4>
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
            <tr v-for="record in selectedEmployee.daily_records" :key="record.date">
              <td>{{ formatDate(record.date) }}</td>
              <td>{{ formatTime(record.clock_in) }}</td>
              <td>{{ formatTime(record.clock_out) }}</td>
              <td>{{ record.hours }} h</td>
            </tr>
          </tbody>
        </table>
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

.stat-card.highlight {
  background: var(--primary);
  color: white;
}

.stat-label {
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.stat-card.highlight .stat-label {
  color: rgba(255, 255, 255, 0.8);
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
}

.salary-amount {
  font-weight: 700;
  color: var(--primary);
}

.modal-lg {
  max-width: 700px;
}

.detail-summary {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
  margin-bottom: 24px;
  padding: 16px;
  background: var(--background);
  border-radius: 8px;
}

.detail-item {
  display: flex;
  justify-content: space-between;
}

.detail-item.highlight {
  grid-column: 1 / -1;
  padding-top: 16px;
  border-top: 1px solid var(--border);
  font-size: 1.25rem;
}

.detail-label {
  color: var(--text-secondary);
}

.detail-value {
  font-weight: 700;
  color: var(--primary);
}

h4 {
  margin-bottom: 16px;
}
</style>
