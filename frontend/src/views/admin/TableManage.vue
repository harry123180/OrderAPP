<script setup>
import { ref, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { adminAPI } from '../../api'

const { t } = useI18n()

const tables = ref([])
const loading = ref(true)
const showModal = ref(false)
const showBatchModal = ref(false)

const newTableNumber = ref(1)
const batchForm = ref({
  count: 10,
  startFrom: 1
})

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

const addTable = async () => {
  try {
    await adminAPI.createTable(newTableNumber.value)
    showModal.value = false
    newTableNumber.value = tables.value.length + 1
    await fetchTables()
  } catch (error) {
    alert(error.response?.data?.error || 'Failed to add table')
  }
}

const addTablesBatch = async () => {
  try {
    await adminAPI.createTablesBatch(batchForm.value.count, batchForm.value.startFrom)
    showBatchModal.value = false
    await fetchTables()
  } catch (error) {
    alert(error.response?.data?.error || 'Failed to add tables')
  }
}

const deleteTable = async (table) => {
  if (confirm(`Delete table ${table.table_number}?`)) {
    try {
      await adminAPI.deleteTable(table.id)
      await fetchTables()
    } catch (error) {
      alert(error.response?.data?.error || 'Failed to delete')
    }
  }
}
</script>

<template>
  <div class="table-manage">
    <div class="page-header">
      <h2>{{ t('admin.table.title') }}</h2>
      <div class="header-actions">
        <button class="btn btn-secondary" @click="showBatchModal = true">
          {{ t('admin.table.batchAdd') }}
        </button>
        <button class="btn btn-primary" @click="showModal = true">
          + {{ t('admin.table.addTable') }}
        </button>
      </div>
    </div>

    <div v-if="loading" class="loading">
      {{ t('common.loading') }}
    </div>

    <div v-else-if="tables.length === 0" class="empty-state">
      <p>{{ t('common.noData') }}</p>
      <button class="btn btn-primary mt-4" @click="showBatchModal = true">
        {{ t('admin.table.batchAdd') }}
      </button>
    </div>

    <div v-else class="tables-grid">
      <div v-for="table in tables" :key="table.id" class="table-card">
        <div class="table-number">{{ table.table_number }}</div>
        <button class="btn btn-sm btn-danger" @click="deleteTable(table)">
          {{ t('common.delete') }}
        </button>
      </div>
    </div>

    <!-- Add Single Table Modal -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>{{ t('admin.table.addTable') }}</h3>
          <button class="modal-close" @click="showModal = false">×</button>
        </div>

        <form @submit.prevent="addTable">
          <div class="form-group">
            <label class="form-label">{{ t('admin.table.tableNumber') }}</label>
            <input type="number" class="form-input" v-model.number="newTableNumber" min="1" required />
          </div>

          <div class="form-actions">
            <button type="button" class="btn btn-secondary" @click="showModal = false">
              {{ t('common.cancel') }}
            </button>
            <button type="submit" class="btn btn-primary">
              {{ t('common.save') }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Batch Add Modal -->
    <div v-if="showBatchModal" class="modal-overlay" @click.self="showBatchModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>{{ t('admin.table.batchAdd') }}</h3>
          <button class="modal-close" @click="showBatchModal = false">×</button>
        </div>

        <form @submit.prevent="addTablesBatch">
          <div class="form-group">
            <label class="form-label">{{ t('admin.table.count') }}</label>
            <input type="number" class="form-input" v-model.number="batchForm.count" min="1" required />
          </div>

          <div class="form-group">
            <label class="form-label">{{ t('admin.table.startFrom') }}</label>
            <input type="number" class="form-input" v-model.number="batchForm.startFrom" min="1" required />
          </div>

          <div class="form-actions">
            <button type="button" class="btn btn-secondary" @click="showBatchModal = false">
              {{ t('common.cancel') }}
            </button>
            <button type="submit" class="btn btn-primary">
              {{ t('common.save') }}
            </button>
          </div>
        </form>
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

.header-actions {
  display: flex;
  gap: 12px;
}

.tables-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  gap: 16px;
}

.table-card {
  background: var(--surface);
  border-radius: 12px;
  padding: 20px;
  text-align: center;
  box-shadow: 0 1px 3px var(--shadow);
}

.table-number {
  font-size: 2rem;
  font-weight: 700;
  color: var(--primary);
  margin-bottom: 12px;
}

.form-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 24px;
}
</style>
