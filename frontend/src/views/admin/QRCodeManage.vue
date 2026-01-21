<script setup>
import { ref, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { adminAPI } from '../../api'

const { t } = useI18n()

const tables = ref([])
const loading = ref(true)
const selectedTable = ref(null)

onMounted(async () => {
  await fetchTables()
})

const fetchTables = async () => {
  try {
    const response = await adminAPI.getTables()
    tables.value = response.data.tables
  } finally {
    loading.value = false
  }
}

const selectTable = (table) => {
  selectedTable.value = table
}

const getQRCodeUrl = (tableId) => {
  return adminAPI.getQRCodeUrl(tableId)
}

const downloadQRCode = (table) => {
  window.open(adminAPI.downloadQRCode(table.id), '_blank')
}

const downloadAll = () => {
  for (const table of tables.value) {
    downloadQRCode(table)
  }
}
</script>

<template>
  <div class="qrcode-manage">
    <div class="page-header">
      <h2>{{ t('admin.qrcode.title') }}</h2>
      <button class="btn btn-primary" @click="downloadAll" v-if="tables.length > 0">
        Download All
      </button>
    </div>

    <div v-if="loading" class="loading">
      {{ t('common.loading') }}
    </div>

    <div v-else-if="tables.length === 0" class="empty-state">
      <p>No tables found. Please add tables first.</p>
      <router-link to="/admin/tables" class="btn btn-primary mt-4">
        {{ t('admin.table.addTable') }}
      </router-link>
    </div>

    <div v-else class="qrcode-container">
      <div class="tables-list">
        <div
          v-for="table in tables"
          :key="table.id"
          class="table-item"
          :class="{ active: selectedTable?.id === table.id }"
          @click="selectTable(table)"
        >
          <span class="table-number">Table {{ table.table_number }}</span>
          <button class="btn btn-sm btn-secondary" @click.stop="downloadQRCode(table)">
            {{ t('admin.qrcode.download') }}
          </button>
        </div>
      </div>

      <div class="qrcode-preview">
        <div v-if="selectedTable" class="preview-content">
          <h3>Table {{ selectedTable.table_number }}</h3>
          <div class="qrcode-image">
            <img :src="getQRCodeUrl(selectedTable.id)" :alt="`Table ${selectedTable.table_number} QR Code`" />
          </div>
          <button class="btn btn-primary btn-lg" @click="downloadQRCode(selectedTable)">
            {{ t('admin.qrcode.download') }}
          </button>
        </div>
        <div v-else class="preview-placeholder">
          <p>Select a table to preview QR code</p>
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
}

.qrcode-container {
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: 24px;
}

@media (max-width: 768px) {
  .qrcode-container {
    grid-template-columns: 1fr;
  }
}

.tables-list {
  background: var(--surface);
  border-radius: 12px;
  padding: 16px;
  max-height: 600px;
  overflow-y: auto;
}

.table-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.table-item:hover {
  background: var(--background);
}

.table-item.active {
  background: var(--primary);
  color: white;
}

.table-item.active .btn {
  background: white;
  color: var(--primary);
}

.table-number {
  font-weight: 600;
}

.qrcode-preview {
  background: var(--surface);
  border-radius: 12px;
  padding: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 400px;
}

.preview-content {
  text-align: center;
}

.preview-content h3 {
  margin-bottom: 24px;
  font-size: 1.5rem;
}

.qrcode-image {
  margin-bottom: 24px;
}

.qrcode-image img {
  max-width: 300px;
  border-radius: 12px;
  box-shadow: 0 4px 12px var(--shadow);
}

.preview-placeholder {
  color: var(--text-secondary);
  text-align: center;
}
</style>
