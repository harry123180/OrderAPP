<script setup>
import { useI18n } from 'vue-i18n'

const { locale } = useI18n()

const switchLanguage = () => {
  const newLocale = locale.value === 'zh-TW' ? 'en' : 'zh-TW'
  locale.value = newLocale
  localStorage.setItem('locale', newLocale)
}
</script>

<template>
  <div id="app">
    <button class="lang-switch" @click="switchLanguage">
      {{ locale === 'zh-TW' ? 'EN' : '中文' }}
    </button>
    <router-view />
  </div>
</template>

<style scoped>
#app {
  min-height: 100vh;
}

.lang-switch {
  position: fixed;
  top: 10px;
  right: 10px;
  z-index: 1000;
  padding: 8px 16px;
  background: #2563eb;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
}

.lang-switch:hover {
  background: #1d4ed8;
}
</style>
