<script setup>
import { ref, onMounted, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { adminAPI } from '../../api'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend)

const { t } = useI18n()

const selectedDate = ref(new Date().toISOString().split('T')[0])
const report = ref(null)
const loading = ref(true)

onMounted(async () => {
  await fetchReport()
})

watch(selectedDate, async () => {
  await fetchReport()
})

const fetchReport = async () => {
  loading.value = true
  try {
    const response = await adminAPI.getDailyReport(selectedDate.value)
    report.value = response.data
  } finally {
    loading.value = false
  }
}

const chartData = ref({
  labels: [],
  datasets: []
})

watch(report, (newReport) => {
  if (newReport && newReport.hourly_data) {
    const hours = Object.keys(newReport.hourly_data).map(h => `${h}:00`)
    const revenues = Object.values(newReport.hourly_data).map(d => d.revenue)

    chartData.value = {
      labels: hours,
      datasets: [
        {
          label: t('admin.report.totalRevenue'),
          data: revenues,
          borderColor: '#2563eb',
          backgroundColor: 'rgba(37, 99, 235, 0.1)',
          fill: true,
          tension: 0.4
        }
      ]
    }
  }
})

const chartOptions = {
  responsive: true,
  plugins: {
    legend: {
      display: false
    }
  },
  scales: {
    y: {
      beginAtZero: true
    }
  }
}
</script>

<template>
  <div class="daily-report">
    <div class="page-header">
      <h2>{{ t('admin.report.dailyTitle') }}</h2>
      <input type="date" class="form-input date-input" v-model="selectedDate" />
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

      <div class="chart-section card">
        <h3>{{ t('admin.report.hourlyTrend') }}</h3>
        <div class="chart-container">
          <Line :data="chartData" :options="chartOptions" />
        </div>
      </div>

      <div class="top-items card">
        <h3>{{ t('admin.report.topItems') }}</h3>
        <div v-if="report.top_items.length === 0" class="empty-state">
          {{ t('common.noData') }}
        </div>
        <table v-else class="table">
          <thead>
            <tr>
              <th>#</th>
              <th>{{ t('admin.menu.name') }}</th>
              <th>{{ t('customer.quantity') }}</th>
              <th>{{ t('admin.report.totalRevenue') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(item, index) in report.top_items" :key="item.name">
              <td>{{ index + 1 }}</td>
              <td>{{ item.name }}</td>
              <td>{{ item.quantity }}</td>
              <td>${{ item.revenue.toFixed(0) }}</td>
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

.date-input {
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

.chart-section {
  margin-bottom: 24px;
}

.chart-section h3 {
  margin-bottom: 16px;
}

.chart-container {
  height: 300px;
}

.top-items h3 {
  margin-bottom: 16px;
}
</style>
