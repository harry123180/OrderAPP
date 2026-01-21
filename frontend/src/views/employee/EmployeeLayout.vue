<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useAuthStore } from '../../stores/auth'

const { t } = useI18n()
const router = useRouter()
const authStore = useAuthStore()

onMounted(async () => {
  await authStore.checkAuth()
  if (!authStore.isAuthenticated) {
    router.push('/pos/login')
  }
})

const goBack = () => {
  if (authStore.isOwner) {
    router.push('/admin/dashboard')
  } else {
    router.push('/pos/dashboard')
  }
}
</script>

<template>
  <div class="employee-layout">
    <header class="employee-header">
      <button class="back-btn" @click="goBack">← {{ t('common.back') }}</button>
      <h1 class="logo">OrderApp</h1>
      <span class="user-name" v-if="authStore.employee">
        {{ authStore.employee.name }}
      </span>
    </header>

    <nav class="employee-nav">
      <router-link to="/employee/hours" class="nav-link">
        {{ t('nav.myHours') }}
      </router-link>
      <router-link to="/employee/schedule" class="nav-link">
        {{ t('nav.mySchedule') }}
      </router-link>
    </nav>

    <main class="employee-main">
      <router-view />
    </main>
  </div>
</template>

<style scoped>
.employee-layout {
  min-height: 100vh;
  background: var(--background);
}

.employee-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}

.back-btn {
  background: none;
  border: none;
  color: var(--primary);
  font-size: 16px;
  cursor: pointer;
  padding: 8px 0;
}

.logo {
  font-size: 1.25rem;
  color: var(--primary);
  margin: 0;
}

.user-name {
  color: var(--text-secondary);
}

.employee-nav {
  display: flex;
  gap: 8px;
  padding: 16px 24px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}

.nav-link {
  padding: 10px 20px;
  border-radius: 20px;
  text-decoration: none;
  color: var(--text-secondary);
  font-weight: 500;
  transition: all 0.2s;
}

.nav-link:hover {
  background: var(--background);
}

.nav-link.router-link-active {
  background: var(--primary);
  color: white;
}

.employee-main {
  padding: 24px;
}
</style>
