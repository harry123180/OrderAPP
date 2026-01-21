<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useAuthStore } from '../../stores/auth'

const { t } = useI18n()
const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const menuOpen = ref(false)

onMounted(async () => {
  await authStore.checkAuth()
  if (!authStore.isAuthenticated || !authStore.isOwner) {
    router.push('/pos/login')
  }
})

const menuItems = [
  { path: '/admin/dashboard', icon: '📊', label: 'nav.dashboard' },
  { path: '/admin/employees', icon: '👥', label: 'nav.employees' },
  { path: '/admin/tables', icon: '🪑', label: 'nav.tables' },
  { path: '/admin/menu', icon: '📋', label: 'nav.menu' },
  { path: '/admin/qrcode', icon: '📱', label: 'nav.qrcode' },
  { path: '/admin/reports/daily', icon: '📈', label: 'nav.dailyReport' },
  { path: '/admin/reports/monthly', icon: '📅', label: 'nav.monthlyReport' },
  { path: '/admin/schedule', icon: '🗓️', label: 'nav.schedule' },
  { path: '/admin/salary', icon: '💰', label: 'nav.salary' },
]

const logout = async () => {
  await authStore.logout()
  router.push('/pos/login')
}

const toggleMenu = () => {
  menuOpen.value = !menuOpen.value
}
</script>

<template>
  <div class="admin-layout">
    <aside class="sidebar" :class="{ open: menuOpen }">
      <div class="sidebar-header">
        <h1 class="logo">OrderApp</h1>
        <span class="role-badge">Admin</span>
      </div>

      <nav class="sidebar-nav">
        <router-link
          v-for="item in menuItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :class="{ active: route.path === item.path }"
          @click="menuOpen = false"
        >
          <span class="nav-icon">{{ item.icon }}</span>
          <span class="nav-label">{{ t(item.label) }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <button class="btn btn-secondary btn-sm" @click="logout">
          {{ t('common.logout') }}
        </button>
      </div>
    </aside>

    <div class="main-area">
      <header class="mobile-header">
        <button class="menu-toggle" @click="toggleMenu">☰</button>
        <h1 class="logo">OrderApp</h1>
      </header>

      <main class="main-content">
        <router-view />
      </main>
    </div>

    <div
      v-if="menuOpen"
      class="sidebar-overlay"
      @click="menuOpen = false"
    ></div>
  </div>
</template>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
}

.sidebar {
  width: 260px;
  background: var(--surface);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  z-index: 100;
}

.sidebar-header {
  padding: 24px;
  border-bottom: 1px solid var(--border);
}

.logo {
  font-size: 1.5rem;
  color: var(--primary);
  margin: 0 0 8px;
}

.role-badge {
  display: inline-block;
  padding: 4px 12px;
  background: var(--warning-light);
  color: var(--warning);
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
}

.sidebar-nav {
  flex: 1;
  padding: 16px 0;
  overflow-y: auto;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 24px;
  color: var(--text-secondary);
  text-decoration: none;
  transition: all 0.2s;
}

.nav-item:hover {
  background: var(--background);
  color: var(--text-primary);
}

.nav-item.active {
  background: var(--primary);
  color: white;
}

.nav-icon {
  font-size: 20px;
}

.nav-label {
  font-weight: 500;
}

.sidebar-footer {
  padding: 24px;
  border-top: 1px solid var(--border);
}

.main-area {
  flex: 1;
  margin-left: 260px;
  display: flex;
  flex-direction: column;
}

.mobile-header {
  display: none;
  padding: 16px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  align-items: center;
  gap: 16px;
}

.menu-toggle {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  padding: 8px;
}

.main-content {
  flex: 1;
  padding: 24px;
}

.sidebar-overlay {
  display: none;
}

@media (max-width: 768px) {
  .sidebar {
    transform: translateX(-100%);
    transition: transform 0.3s;
  }

  .sidebar.open {
    transform: translateX(0);
  }

  .main-area {
    margin-left: 0;
  }

  .mobile-header {
    display: flex;
  }

  .sidebar-overlay {
    display: block;
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    z-index: 99;
  }
}
</style>
