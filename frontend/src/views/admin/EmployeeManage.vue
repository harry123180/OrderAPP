<script setup>
import { ref, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { adminAPI } from '../../api'

const { t } = useI18n()

const employees = ref([])
const loading = ref(true)
const showModal = ref(false)
const editingEmployee = ref(null)

const form = ref({
  name: '',
  role: 'staff',
  hourly_wage: 0
})

onMounted(async () => {
  await fetchEmployees()
})

const fetchEmployees = async () => {
  try {
    const response = await adminAPI.getEmployees(true)
    employees.value = response.data.employees
  } finally {
    loading.value = false
  }
}

const openAddModal = () => {
  editingEmployee.value = null
  form.value = { name: '', role: 'staff', hourly_wage: 0 }
  showModal.value = true
}

const openEditModal = (employee) => {
  editingEmployee.value = employee
  form.value = {
    name: employee.name,
    role: employee.role,
    hourly_wage: employee.hourly_wage
  }
  showModal.value = true
}

const saveEmployee = async () => {
  try {
    if (editingEmployee.value) {
      await adminAPI.updateEmployee(editingEmployee.value.id, form.value)
    } else {
      await adminAPI.createEmployee(form.value)
    }
    showModal.value = false
    await fetchEmployees()
  } catch (error) {
    alert(error.response?.data?.error || 'Failed to save')
  }
}

const archiveEmployee = async (employee) => {
  if (confirm(`Archive ${employee.name}?`)) {
    try {
      await adminAPI.archiveEmployee(employee.id)
      await fetchEmployees()
    } catch (error) {
      alert(error.response?.data?.error || 'Failed to archive')
    }
  }
}
</script>

<template>
  <div class="employee-manage">
    <div class="page-header">
      <h2>{{ t('admin.employee.title') }}</h2>
      <button class="btn btn-primary" @click="openAddModal">
        + {{ t('admin.employee.addEmployee') }}
      </button>
    </div>

    <div v-if="loading" class="loading">
      {{ t('common.loading') }}
    </div>

    <div v-else class="card">
      <table class="table">
        <thead>
          <tr>
            <th>{{ t('admin.employee.name') }}</th>
            <th>{{ t('admin.employee.role') }}</th>
            <th>{{ t('admin.employee.hourlyWage') }}</th>
            <th>{{ t('admin.employee.status') }}</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="employee in employees" :key="employee.id">
            <td>{{ employee.name }}</td>
            <td>
              <span class="badge" :class="employee.role === 'owner' ? 'badge-warning' : 'badge-success'">
                {{ employee.role === 'owner' ? t('admin.employee.owner') : t('admin.employee.staff') }}
              </span>
            </td>
            <td>${{ employee.hourly_wage }}</td>
            <td>
              <span class="badge" :class="employee.is_active ? 'badge-success' : 'badge-danger'">
                {{ employee.is_active ? t('admin.employee.active') : t('admin.employee.archived') }}
              </span>
            </td>
            <td class="actions">
              <button class="btn btn-sm btn-secondary" @click="openEditModal(employee)">
                {{ t('common.edit') }}
              </button>
              <button
                v-if="employee.is_active && employee.role !== 'owner'"
                class="btn btn-sm btn-danger"
                @click="archiveEmployee(employee)"
              >
                {{ t('admin.employee.archive') }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Modal -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>{{ editingEmployee ? t('admin.employee.editEmployee') : t('admin.employee.addEmployee') }}</h3>
          <button class="modal-close" @click="showModal = false">×</button>
        </div>

        <form @submit.prevent="saveEmployee">
          <div class="form-group">
            <label class="form-label">{{ t('admin.employee.name') }}</label>
            <input type="text" class="form-input" v-model="form.name" required />
          </div>

          <div class="form-group">
            <label class="form-label">{{ t('admin.employee.role') }}</label>
            <select class="form-select" v-model="form.role">
              <option value="staff">{{ t('admin.employee.staff') }}</option>
              <option value="owner">{{ t('admin.employee.owner') }}</option>
            </select>
          </div>

          <div class="form-group">
            <label class="form-label">{{ t('admin.employee.hourlyWage') }}</label>
            <input type="number" class="form-input" v-model.number="form.hourly_wage" min="0" />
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

.actions {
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
