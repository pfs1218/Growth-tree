import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export const useHabitStore = defineStore('habit', () => {
  const habits = ref([])
  const todayHabits = ref([])

  async function fetchHabits() {
    const res = await api.get('/habit')
    habits.value = res.data.habits
    return res.data.habits
  }

  async function fetchTodayHabits() {
    const res = await api.get('/habit/today')
    todayHabits.value = res.data.habits
    return res.data.habits
  }

  async function createHabit(data) {
    const res = await api.post('/habit', data)
    habits.value.push(res.data.habit)
    return res.data
  }

  async function checkin(habitId, note = '') {
    const res = await api.post(`/habit/${habitId}/checkin`, { note })
    // 更新习惯状态
    const idx = habits.value.findIndex(h => h.id === habitId)
    if (idx !== -1) {
      habits.value[idx] = res.data.habit
    }
    const todayIdx = todayHabits.value.findIndex(h => h.id === habitId)
    if (todayIdx !== -1) {
      todayHabits.value[todayIdx] = { ...todayHabits.value[todayIdx], ...res.data.habit, checked_today: true }
    }
    return res.data
  }

  async function deleteHabit(habitId) {
    await api.delete(`/habit/${habitId}`)
    habits.value = habits.value.filter(h => h.id !== habitId)
    todayHabits.value = todayHabits.value.filter(h => h.id !== habitId)
  }

  async function getStreaks() {
    const res = await api.get('/habit/streaks')
    return res.data.streaks
  }

  return {
    habits,
    todayHabits,
    fetchHabits,
    fetchTodayHabits,
    createHabit,
    checkin,
    deleteHabit,
    getStreaks
  }
})
