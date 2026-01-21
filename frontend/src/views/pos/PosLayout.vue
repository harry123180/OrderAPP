<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useAuthStore } from '../../stores/auth'
import { employeeAPI } from '../../api'

const { t } = useI18n()
const router = useRouter()
const authStore = useAuthStore()

const clockStatus = ref(null)

onMounted(async () => {
  await authStore.checkAuth()
  if (!authStore.isAuthenticated) {
    router.push('/pos/login')
    return
  }
  await fetchClockStatus()
})

const fetchClockStatus = async () => {
  try {
    const response = await employeeAPI.getClockStatus()
    clockStatus.value = response.data
  } catch (error) {
    console.error('Failed to fetch clock status:', error)
  }
}

const handleClockIn = async () => {
  try {
    await employeeAPI.clockIn()
    await fetchClockStatus()
  } catch (error) {
    alert(error.response?.data?.error || 'Failed to clock in')
  }
}

const handleClockOut = async () => {
  try {
    await employeeAPI.clockOut()
    await fetchClockStatus()
  } catch (error) {
    alert(error.response?.data?.error || 'Failed to clock out')
  }
}

const logout = async () => {
  await authStore.logout()
  router.push('/pos/login')
}

const goToEmployeeHours = () => {
  router.push('/employee/hours')
}

const goToEmployeeSchedule = () => {
  router.push('/employee/schedule')
}
</script>

<template>
  <div class="pos-layout">
    <header class="pos-header">
      <div class="header-left">
        <h1 class="logo">OrderApp</h1>
        <span class="user-name" v-if="authStore.employee">
          {{ t('auth.welcome') }}, {{ authStore.employee.name }}
        </span>
      </div>

      <div class="header-right">
        <div class="clock-status" v-if="clockStatus">
          <span
            class="status-badge"
            :class="{
              'clocked-in': clockStatus.status === 'clocked_in',
              'clocked-out': clockStatus.status === 'clocked_out' || clockStatus.status === 'not_clocked_in'
            }"
          >
            {{
              clockStatus.status === 'clocked_in' ? t('pos.clockedIn') :
              clockStatus.status === 'clocked_out' ? t('pos.clockedOut') :
              t('pos.notClockedIn')
            }}
          </span>

          <button
            v-if="clockStatus.status === 'not_clocked_in'"
            class="btn btn-success btn-sm"
            @click="handleClockIn"
          >
            {{ t('pos.clockIn') }}
          </button>
          <button
            v-else-if="clockStatus.status === 'clocked_in'"
            class="btn btn-danger btn-sm"
            @click="handleClockOut"
          >
            {{ t('pos.clockOut') }}
          </button>
        </div>

        <div class="header-actions">
          <button class="btn btn-secondary btn-sm" @click="goToEmployeeHours">
            {{ t('nav.myHours') }}
          </button>
          <button class="btn btn-secondary btn-sm" @click="goToEmployeeSchedule">
            {{ t('nav.mySchedule') }}
          </button>
          <button class="btn btn-secondary btn-sm" @click="logout">
            {{ t('common.logout') }}
          </button>
        </div>
      </div>
    </header>

    <main class="pos-main">
      <router-view />
    </main>
  </div>
</template>

<style scoped>
.pos-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.pos-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  flex-wrap: wrap;
  gap: 16px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.logo {
  font-size: 1.5rem;
  color: var(--primary);
  margin: 0;
}

.user-name {
  color: var(--text-secondary);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.clock-status {
  display: flex;
  align-items: center;
  gap: 12px;
}

.status-badge {
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 500;
}

.status-badge.clocked-in {
  background: var(--success-light);
  color: var(--success);
}

.status-badge.clocked-out {
  background: var(--danger-light);
  color: var(--danger);
}

.header-actions {
  display: flex;
  gap: 8px;
}

.pos-main {
  flex: 1;
  padding: 24px;
}

@media (max-width: 768px) {
  .pos-header {
    padding: 12px 16px;
  }

  .header-actions {
    flex-wrap: wrap;
  }
}
</style>
