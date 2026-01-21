<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { adminAPI } from '../../api'

const { t } = useI18n()

const employees = ref([])
const schedules = ref([])
const loading = ref(true)

const today = new Date()
const currentWeekStart = ref(getWeekStart(today))

function getWeekStart(date) {
  const d = new Date(date)
  const day = d.getDay()
  d.setDate(d.getDate() - day)
  return d.toISOString().split('T')[0]
}

const weekDays = computed(() => {
  const days = []
  const start = new Date(currentWeekStart.value)
  for (let i = 0; i < 7; i++) {
    const date = new Date(start)
    date.setDate(date.getDate() + i)
    days.push({
      date: date.toISOString().split('T')[0],
      dayName: date.toLocaleDateString('en-US', { weekday: 'short' }),
      dayNum: date.getDate()
    })
  }
  return days
})

const weekEnd = computed(() => {
  const end = new Date(currentWeekStart.value)
  end.setDate(end.getDate() + 6)
  return end.toISOString().split('T')[0]
})

onMounted(async () => {
  await fetchData()
})

watch(currentWeekStart, async () => {
  await fetchSchedules()
})

const fetchData = async () => {
  loading.value = true
  try {
    const [empRes, schedRes] = await Promise.all([
      adminAPI.getEmployees(),
      adminAPI.getSchedules(currentWeekStart.value, weekEnd.value)
    ])
    employees.value = empRes.data.employees.filter(e => e.role !== 'owner')
    schedules.value = schedRes.data.schedules
  } finally {
    loading.value = false
  }
}

const fetchSchedules = async () => {
  try {
    const response = await adminAPI.getSchedules(currentWeekStart.value, weekEnd.value)
    schedules.value = response.data.schedules
  } catch (error) {
    console.error('Failed to fetch schedules:', error)
  }
}

const getSchedule = (employeeId, date) => {
  return schedules.value.find(s => s.employee_id === employeeId && s.date === date)
}

const toggleShift = async (employeeId, date, shift) => {
  const existing = getSchedule(employeeId, date)

  if (existing && existing.shift === shift) {
    // Remove
    try {
      await adminAPI.deleteSchedule(existing.id)
      await fetchSchedules()
    } catch (error) {
      alert('Failed to delete schedule')
    }
  } else {
    // Add or update
    try {
      await adminAPI.createSchedule({
        employee_id: employeeId,
        date: date,
        shift: shift
      })
      await fetchSchedules()
    } catch (error) {
      alert('Failed to save schedule')
    }
  }
}

const prevWeek = () => {
  const d = new Date(currentWeekStart.value)
  d.setDate(d.getDate() - 7)
  currentWeekStart.value = d.toISOString().split('T')[0]
}

const nextWeek = () => {
  const d = new Date(currentWeekStart.value)
  d.setDate(d.getDate() + 7)
  currentWeekStart.value = d.toISOString().split('T')[0]
}

const goToToday = () => {
  currentWeekStart.value = getWeekStart(new Date())
}
</script>

<template>
  <div class="schedule-page">
    <div class="page-header">
      <h2>{{ t('admin.schedule.title') }}</h2>
      <div class="week-nav">
        <button class="btn btn-secondary btn-sm" @click="prevWeek">&lt;</button>
        <button class="btn btn-secondary btn-sm" @click="goToToday">Today</button>
        <button class="btn btn-secondary btn-sm" @click="nextWeek">&gt;</button>
      </div>
    </div>

    <div v-if="loading" class="loading">
      {{ t('common.loading') }}
    </div>

    <div v-else-if="employees.length === 0" class="empty-state">
      <p>No staff members found.</p>
    </div>

    <div v-else class="schedule-table-wrapper">
      <table class="schedule-table">
        <thead>
          <tr>
            <th class="employee-col">{{ t('admin.employee.name') }}</th>
            <th v-for="day in weekDays" :key="day.date" class="day-col">
              <div class="day-header">
                <span class="day-name">{{ day.dayName }}</span>
                <span class="day-num">{{ day.dayNum }}</span>
              </div>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="employee in employees" :key="employee.id">
            <td class="employee-name">{{ employee.name }}</td>
            <td v-for="day in weekDays" :key="day.date" class="schedule-cell">
              <div class="shift-buttons">
                <button
                  class="shift-btn morning"
                  :class="{ active: getSchedule(employee.id, day.date)?.shift === 'morning' }"
                  @click="toggleShift(employee.id, day.date, 'morning')"
                >
                  {{ t('admin.schedule.morning') }}
                </button>
                <button
                  class="shift-btn evening"
                  :class="{ active: getSchedule(employee.id, day.date)?.shift === 'evening' }"
                  @click="toggleShift(employee.id, day.date, 'evening')"
                >
                  {{ t('admin.schedule.evening') }}
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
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

.week-nav {
  display: flex;
  gap: 8px;
}

.schedule-table-wrapper {
  overflow-x: auto;
}

.schedule-table {
  width: 100%;
  border-collapse: collapse;
  background: var(--surface);
  border-radius: 12px;
  overflow: hidden;
}

.schedule-table th,
.schedule-table td {
  padding: 12px;
  border: 1px solid var(--border);
}

.schedule-table th {
  background: var(--background);
  font-weight: 600;
}

.employee-col {
  width: 150px;
  text-align: left;
}

.day-col {
  min-width: 100px;
  text-align: center;
}

.day-header {
  display: flex;
  flex-direction: column;
}

.day-name {
  font-size: 12px;
  color: var(--text-secondary);
}

.day-num {
  font-size: 18px;
  font-weight: 700;
}

.employee-name {
  font-weight: 500;
}

.schedule-cell {
  padding: 8px !important;
}

.shift-buttons {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.shift-btn {
  padding: 6px 12px;
  border: 1px solid var(--border);
  border-radius: 4px;
  background: var(--background);
  cursor: pointer;
  font-size: 12px;
  transition: all 0.2s;
}

.shift-btn:hover {
  border-color: var(--primary);
}

.shift-btn.morning.active {
  background: #fef3c7;
  border-color: #f59e0b;
  color: #92400e;
}

.shift-btn.evening.active {
  background: #dbeafe;
  border-color: #3b82f6;
  color: #1e40af;
}
</style>
