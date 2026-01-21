<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useAuthStore } from '../../stores/auth'
import { authAPI } from '../../api'

const { t } = useI18n()
const router = useRouter()
const authStore = useAuthStore()

const employees = ref([])
const loading = ref(true)

onMounted(async () => {
  try {
    const response = await authAPI.getEmployees()
    employees.value = response.data.employees
  } finally {
    loading.value = false
  }
})

const selectEmployee = async (employee) => {
  try {
    await authStore.login(employee.id)
    if (employee.role === 'owner') {
      router.push('/admin/dashboard')
    } else {
      router.push('/pos/dashboard')
    }
  } catch (error) {
    console.error('Login failed:', error)
  }
}
</script>

<template>
  <div class="login-page">
    <div class="login-container">
      <h1 class="login-title">OrderApp</h1>
      <h2 class="login-subtitle">{{ t('auth.selectEmployee') }}</h2>

      <div v-if="loading" class="loading">
        {{ t('common.loading') }}
      </div>

      <div v-else class="employee-grid">
        <button
          v-for="employee in employees"
          :key="employee.id"
          class="employee-card"
          :class="{ 'owner': employee.role === 'owner' }"
          @click="selectEmployee(employee)"
        >
          <div class="employee-avatar">
            {{ employee.name.charAt(0) }}
          </div>
          <div class="employee-name">{{ employee.name }}</div>
          <div class="employee-role">
            {{ employee.role === 'owner' ? t('admin.employee.owner') : t('admin.employee.staff') }}
          </div>
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--background);
  padding: 20px;
}

.login-container {
  text-align: center;
  width: 100%;
  max-width: 600px;
}

.login-title {
  font-size: 2.5rem;
  color: var(--primary);
  margin-bottom: 8px;
}

.login-subtitle {
  font-size: 1.25rem;
  color: var(--text-secondary);
  margin-bottom: 32px;
  font-weight: 400;
}

.employee-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 16px;
}

.employee-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 24px 16px;
  background: var(--surface);
  border: 2px solid var(--border);
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.employee-card:hover {
  border-color: var(--primary);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px var(--shadow);
}

.employee-card.owner {
  border-color: var(--warning);
}

.employee-card.owner:hover {
  border-color: var(--warning);
  background: var(--warning-light);
}

.employee-avatar {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: var(--primary);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 12px;
}

.employee-card.owner .employee-avatar {
  background: var(--warning);
}

.employee-name {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.employee-role {
  font-size: 14px;
  color: var(--text-secondary);
}
</style>
