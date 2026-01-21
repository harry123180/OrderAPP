<script setup>
import { ref, onMounted, watch, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { employeeAPI } from '../../api'

const { t } = useI18n()

const today = new Date()
const selectedYear = ref(today.getFullYear())
const selectedMonth = ref(today.getMonth() + 1)
const schedules = ref([])
const loading = ref(true)

onMounted(async () => {
  await fetchSchedule()
})

watch([selectedYear, selectedMonth], async () => {
  await fetchSchedule()
})

const fetchSchedule = async () => {
  loading.value = true
  try {
    const response = await employeeAPI.getMyMonthlySchedule(selectedYear.value, selectedMonth.value)
    schedules.value = response.data.schedules
  } catch (error) {
    console.error('Failed to fetch schedule:', error)
  } finally {
    loading.value = false
  }
}

const months = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December'
]

const years = computed(() => {
  const current = new Date().getFullYear()
  return [current - 1, current, current + 1]
})

const daysInMonth = computed(() => {
  return new Date(selectedYear.value, selectedMonth.value, 0).getDate()
})

const calendarDays = computed(() => {
  const days = []
  const firstDay = new Date(selectedYear.value, selectedMonth.value - 1, 1).getDay()

  // Empty cells for days before the first
  for (let i = 0; i < firstDay; i++) {
    days.push({ day: null })
  }

  // Days of the month
  for (let day = 1; day <= daysInMonth.value; day++) {
    const dateStr = `${selectedYear.value}-${String(selectedMonth.value).padStart(2, '0')}-${String(day).padStart(2, '0')}`
    const schedule = schedules.value.find(s => s.date === dateStr)
    days.push({
      day,
      date: dateStr,
      shift: schedule?.shift || null,
      isToday: isToday(dateStr)
    })
  }

  return days
})

const isToday = (dateStr) => {
  return dateStr === today.toISOString().split('T')[0]
}

const getShiftLabel = (shift) => {
  if (shift === 'morning') return t('admin.schedule.morning')
  if (shift === 'evening') return t('admin.schedule.evening')
  return ''
}
</script>

<template>
  <div class="my-schedule">
    <div class="page-header">
      <h2>{{ t('employee.mySchedule') }}</h2>
      <div class="date-selectors">
        <select class="form-select" v-model="selectedYear">
          <option v-for="year in years" :key="year" :value="year">{{ year }}</option>
        </select>
        <select class="form-select" v-model="selectedMonth">
          <option v-for="(month, index) in months" :key="index" :value="index + 1">{{ month }}</option>
        </select>
      </div>
    </div>

    <div v-if="loading" class="loading">
      {{ t('common.loading') }}
    </div>

    <div v-else class="calendar card">
      <div class="calendar-header">
        <span>Sun</span>
        <span>Mon</span>
        <span>Tue</span>
        <span>Wed</span>
        <span>Thu</span>
        <span>Fri</span>
        <span>Sat</span>
      </div>
      <div class="calendar-grid">
        <div
          v-for="(cell, index) in calendarDays"
          :key="index"
          class="calendar-cell"
          :class="{
            empty: !cell.day,
            today: cell.isToday,
            'has-shift': cell.shift
          }"
        >
          <span v-if="cell.day" class="day-number">{{ cell.day }}</span>
          <span
            v-if="cell.shift"
            class="shift-badge"
            :class="cell.shift"
          >
            {{ getShiftLabel(cell.shift) }}
          </span>
        </div>
      </div>
    </div>

    <div class="legend">
      <div class="legend-item">
        <span class="shift-badge morning">{{ t('admin.schedule.morning') }}</span>
      </div>
      <div class="legend-item">
        <span class="shift-badge evening">{{ t('admin.schedule.evening') }}</span>
      </div>
    </div>

    <div class="upcoming card">
      <h3>Upcoming Shifts</h3>
      <div v-if="schedules.length === 0" class="empty-state">
        {{ t('common.noData') }}
      </div>
      <div v-else class="schedule-list">
        <div v-for="schedule in schedules" :key="schedule.id" class="schedule-item">
          <span class="schedule-date">{{ schedule.date }}</span>
          <span class="shift-badge" :class="schedule.shift">
            {{ getShiftLabel(schedule.shift) }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.my-schedule {
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 16px;
}

.date-selectors {
  display: flex;
  gap: 12px;
}

.date-selectors .form-select {
  width: auto;
}

.calendar {
  margin-bottom: 24px;
}

.calendar-header {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px;
  margin-bottom: 8px;
  text-align: center;
  font-weight: 600;
  color: var(--text-secondary);
  font-size: 14px;
}

.calendar-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px;
}

.calendar-cell {
  aspect-ratio: 1;
  padding: 8px;
  border-radius: 8px;
  background: var(--background);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 70px;
}

.calendar-cell.empty {
  background: transparent;
}

.calendar-cell.today {
  border: 2px solid var(--primary);
}

.calendar-cell.has-shift {
  background: var(--surface);
}

.day-number {
  font-weight: 600;
  font-size: 14px;
  margin-bottom: 4px;
}

.shift-badge {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
}

.shift-badge.morning {
  background: #fef3c7;
  color: #92400e;
}

.shift-badge.evening {
  background: #dbeafe;
  color: #1e40af;
}

.legend {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.upcoming h3 {
  margin-bottom: 16px;
}

.schedule-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.schedule-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: var(--background);
  border-radius: 8px;
}

.schedule-date {
  font-weight: 500;
}
</style>
