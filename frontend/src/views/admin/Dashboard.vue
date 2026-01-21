<script setup>
import { ref, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { adminAPI } from '../../api'

const { t } = useI18n()

const stats = ref({
  employees: 0,
  tables: 0,
  menuItems: 0,
  todayRevenue: 0,
  todayOrders: 0
})
const loading = ref(true)

onMounted(async () => {
  try {
    const [employees, tables, menu, dailyReport] = await Promise.all([
      adminAPI.getEmployees(),
      adminAPI.getTables(),
      adminAPI.getMenu(),
      adminAPI.getDailyReport()
    ])

    stats.value = {
      employees: employees.data.employees.length,
      tables: tables.data.tables.length,
      menuItems: menu.data.items.length,
      todayRevenue: dailyReport.data.total_revenue,
      todayOrders: dailyReport.data.total_orders
    }
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="dashboard">
    <h2 class="page-title">{{ t('nav.dashboard') }}</h2>

    <div v-if="loading" class="loading">
      {{ t('common.loading') }}
    </div>

    <div v-else class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon">👥</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.employees }}</div>
          <div class="stat-label">{{ t('nav.employees') }}</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon">🪑</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.tables }}</div>
          <div class="stat-label">{{ t('nav.tables') }}</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon">📋</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.menuItems }}</div>
          <div class="stat-label">{{ t('nav.menu') }}</div>
        </div>
      </div>

      <div class="stat-card highlight">
        <div class="stat-icon">💰</div>
        <div class="stat-info">
          <div class="stat-value">${{ stats.todayRevenue.toFixed(0) }}</div>
          <div class="stat-label">Today's Revenue</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon">🧾</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.todayOrders }}</div>
          <div class="stat-label">Today's Orders</div>
        </div>
      </div>
    </div>

    <div class="quick-actions">
      <h3>Quick Actions</h3>
      <div class="actions-grid">
        <router-link to="/admin/employees" class="action-card">
          <span class="action-icon">👥</span>
          <span>{{ t('admin.employee.addEmployee') }}</span>
        </router-link>
        <router-link to="/admin/menu" class="action-card">
          <span class="action-icon">📋</span>
          <span>{{ t('admin.menu.addItem') }}</span>
        </router-link>
        <router-link to="/admin/qrcode" class="action-card">
          <span class="action-icon">📱</span>
          <span>{{ t('admin.qrcode.generate') }}</span>
        </router-link>
        <router-link to="/admin/reports/daily" class="action-card">
          <span class="action-icon">📈</span>
          <span>{{ t('nav.dailyReport') }}</span>
        </router-link>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dashboard {
  max-width: 1200px;
}

.page-title {
  margin-bottom: 24px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  margin-bottom: 32px;
}

.stat-card {
  background: var(--surface);
  border-radius: 12px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 1px 3px var(--shadow);
}

.stat-card.highlight {
  background: var(--primary);
  color: white;
}

.stat-icon {
  font-size: 32px;
}

.stat-value {
  font-size: 1.75rem;
  font-weight: 700;
}

.stat-label {
  font-size: 14px;
  opacity: 0.8;
}

.quick-actions {
  margin-top: 32px;
}

.quick-actions h3 {
  margin-bottom: 16px;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
}

.action-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 24px;
  background: var(--surface);
  border-radius: 12px;
  text-decoration: none;
  color: var(--text-primary);
  transition: all 0.2s;
  box-shadow: 0 1px 3px var(--shadow);
}

.action-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px var(--shadow);
}

.action-icon {
  font-size: 32px;
}
</style>
