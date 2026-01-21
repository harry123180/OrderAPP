<script setup>
import { ref, onMounted, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { adminAPI } from '../../api'

const { t } = useI18n()

const menuItems = ref([])
const loading = ref(true)
const showModal = ref(false)
const editingItem = ref(null)

const form = ref({
  name: '',
  price: 0,
  category: ''
})

const categories = computed(() => {
  const cats = new Set(menuItems.value.map(i => i.category).filter(Boolean))
  return Array.from(cats)
})

onMounted(async () => {
  await fetchMenu()
})

const fetchMenu = async () => {
  try {
    const response = await adminAPI.getMenu()
    menuItems.value = response.data.items
  } finally {
    loading.value = false
  }
}

const openAddModal = () => {
  editingItem.value = null
  form.value = { name: '', price: 0, category: '' }
  showModal.value = true
}

const openEditModal = (item) => {
  editingItem.value = item
  form.value = {
    name: item.name,
    price: item.price,
    category: item.category || ''
  }
  showModal.value = true
}

const saveItem = async () => {
  try {
    if (editingItem.value) {
      await adminAPI.updateMenuItem(editingItem.value.id, form.value)
    } else {
      await adminAPI.createMenuItem(form.value)
    }
    showModal.value = false
    await fetchMenu()
  } catch (error) {
    alert(error.response?.data?.error || 'Failed to save')
  }
}

const deleteItem = async (item) => {
  if (confirm(`Delete ${item.name}?`)) {
    try {
      await adminAPI.deleteMenuItem(item.id)
      await fetchMenu()
    } catch (error) {
      alert(error.response?.data?.error || 'Failed to delete')
    }
  }
}

const groupedItems = computed(() => {
  const groups = {}
  for (const item of menuItems.value) {
    const category = item.category || 'Other'
    if (!groups[category]) {
      groups[category] = []
    }
    groups[category].push(item)
  }
  return groups
})
</script>

<template>
  <div class="menu-manage">
    <div class="page-header">
      <h2>{{ t('admin.menu.title') }}</h2>
      <button class="btn btn-primary" @click="openAddModal">
        + {{ t('admin.menu.addItem') }}
      </button>
    </div>

    <div v-if="loading" class="loading">
      {{ t('common.loading') }}
    </div>

    <div v-else-if="menuItems.length === 0" class="empty-state">
      <p>{{ t('common.noData') }}</p>
      <button class="btn btn-primary mt-4" @click="openAddModal">
        {{ t('admin.menu.addItem') }}
      </button>
    </div>

    <div v-else>
      <div v-for="(items, category) in groupedItems" :key="category" class="category-section">
        <h3 class="category-title">{{ category }}</h3>
        <div class="menu-grid">
          <div v-for="item in items" :key="item.id" class="menu-card">
            <div class="menu-info">
              <div class="menu-name">{{ item.name }}</div>
              <div class="menu-price">${{ item.price }}</div>
            </div>
            <div class="menu-actions">
              <button class="btn btn-sm btn-secondary" @click="openEditModal(item)">
                {{ t('common.edit') }}
              </button>
              <button class="btn btn-sm btn-danger" @click="deleteItem(item)">
                {{ t('common.delete') }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>{{ editingItem ? t('admin.menu.editItem') : t('admin.menu.addItem') }}</h3>
          <button class="modal-close" @click="showModal = false">×</button>
        </div>

        <form @submit.prevent="saveItem">
          <div class="form-group">
            <label class="form-label">{{ t('admin.menu.name') }}</label>
            <input type="text" class="form-input" v-model="form.name" required />
          </div>

          <div class="form-group">
            <label class="form-label">{{ t('admin.menu.price') }}</label>
            <input type="number" class="form-input" v-model.number="form.price" min="0" required />
          </div>

          <div class="form-group">
            <label class="form-label">{{ t('admin.menu.category') }}</label>
            <input
              type="text"
              class="form-input"
              v-model="form.category"
              :list="'categories'"
              :placeholder="'e.g. Main, Drinks, Dessert'"
            />
            <datalist id="categories">
              <option v-for="cat in categories" :key="cat" :value="cat" />
            </datalist>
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
  </div>
</template>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.category-section {
  margin-bottom: 32px;
}

.category-title {
  margin-bottom: 16px;
  color: var(--text-secondary);
  font-size: 1rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.menu-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.menu-card {
  background: var(--surface);
  border-radius: 12px;
  padding: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 1px 3px var(--shadow);
}

.menu-name {
  font-weight: 600;
  font-size: 1.1rem;
  margin-bottom: 4px;
}

.menu-price {
  color: var(--primary);
  font-weight: 700;
  font-size: 1.25rem;
}

.menu-actions {
  display: flex;
  gap: 8px;
}

.form-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 24px;
}
</style>
