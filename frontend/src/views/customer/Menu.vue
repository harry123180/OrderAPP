<script setup>
import { ref, onMounted, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { customerAPI } from '../../api'
import { useCartStore } from '../../stores/cart'

const { t } = useI18n()
const cartStore = useCartStore()

const menuItems = ref([])
const categories = ref({})
const loading = ref(true)
const activeCategory = ref(null)

onMounted(async () => {
  await fetchMenu()
})

const fetchMenu = async () => {
  try {
    const response = await customerAPI.getMenu()
    menuItems.value = response.data.items
    categories.value = response.data.categories

    // Set first category as active
    const cats = Object.keys(categories.value)
    if (cats.length > 0) {
      activeCategory.value = cats[0]
    }
  } finally {
    loading.value = false
  }
}

const categoryList = computed(() => Object.keys(categories.value))

const addToCart = (item) => {
  cartStore.addItem(item)
}

const getCartQuantity = (itemId) => {
  const cartItem = cartStore.items.find(i => i.menu_item_id === itemId)
  return cartItem ? cartItem.quantity : 0
}
</script>

<template>
  <div class="menu-page">
    <div v-if="loading" class="loading">
      {{ t('common.loading') }}
    </div>

    <template v-else>
      <!-- Category Tabs -->
      <div class="category-tabs">
        <button
          v-for="cat in categoryList"
          :key="cat"
          class="category-tab"
          :class="{ active: activeCategory === cat }"
          @click="activeCategory = cat"
        >
          {{ cat }}
        </button>
      </div>

      <!-- Menu Items -->
      <div class="menu-list">
        <div
          v-for="item in categories[activeCategory]"
          :key="item.id"
          class="menu-item"
        >
          <div class="item-info">
            <div class="item-name">{{ item.name }}</div>
            <div class="item-price">${{ item.price }}</div>
          </div>
          <div class="item-action">
            <span v-if="getCartQuantity(item.id) > 0" class="item-qty">
              {{ getCartQuantity(item.id) }}
            </span>
            <button class="add-btn" @click="addToCart(item)">
              +
            </button>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.menu-page {
  max-width: 600px;
  margin: 0 auto;
}

.category-tabs {
  display: flex;
  gap: 8px;
  overflow-x: auto;
  padding-bottom: 16px;
  margin-bottom: 16px;
  -webkit-overflow-scrolling: touch;
}

.category-tab {
  padding: 10px 20px;
  border: none;
  background: var(--surface);
  border-radius: 20px;
  cursor: pointer;
  font-weight: 500;
  white-space: nowrap;
  transition: all 0.2s;
}

.category-tab:hover {
  background: var(--border);
}

.category-tab.active {
  background: var(--primary);
  color: white;
}

.menu-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.menu-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  background: var(--surface);
  border-radius: 12px;
  box-shadow: 0 1px 3px var(--shadow);
}

.item-name {
  font-weight: 600;
  font-size: 16px;
  margin-bottom: 4px;
}

.item-price {
  color: var(--primary);
  font-weight: 700;
  font-size: 18px;
}

.item-action {
  display: flex;
  align-items: center;
  gap: 12px;
}

.item-qty {
  background: var(--primary);
  color: white;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
}

.add-btn {
  width: 44px;
  height: 44px;
  border: none;
  background: var(--success);
  color: white;
  border-radius: 50%;
  font-size: 24px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.add-btn:hover {
  transform: scale(1.1);
}

.add-btn:active {
  transform: scale(0.95);
}
</style>
