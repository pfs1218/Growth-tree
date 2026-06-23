import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export const useTreeStore = defineStore('tree', () => {
  const trees = ref([])
  const currentTree = ref(null)
  const goals = ref([])
  const weather = ref(null)
  const tomorrowWeather = ref(null)

  async function fetchTrees() {
    const res = await api.get('/tree')
    trees.value = res.data.trees
    return res.data.trees
  }

  async function fetchTree(id) {
    const res = await api.get(`/tree/${id}`)
    currentTree.value = res.data.tree
    goals.value = res.data.goals
    return res.data
  }

  async function createTree(data) {
    const res = await api.post('/tree', data)
    trees.value.push(res.data.tree)
    return res.data
  }

  async function waterTree(id) {
    const res = await api.post(`/tree/${id}/water`)
    // 更新树状态
    const idx = trees.value.findIndex(t => t.id === id)
    if (idx !== -1) {
      trees.value[idx] = res.data.tree
    }
    if (currentTree.value && currentTree.value.id === id) {
      currentTree.value = res.data.tree
    }
    weather.value = res.data.weather
    return res.data
  }

  async function fetchWeather() {
    const res = await api.get('/weather')
    weather.value = res.data.weather
    tomorrowWeather.value = res.data.tomorrow
    return res.data
  }

  async function createGoal(treeId, data) {
    const res = await api.post(`/tree/${treeId}/goals`, data)
    goals.value.push(res.data.goal)
    return res.data
  }

  async function completeGoal(goalId) {
    const res = await api.put(`/tree/goals/${goalId}/complete`)
    // 更新目标列表
    const idx = goals.value.findIndex(g => g.id === goalId)
    if (idx !== -1) {
      goals.value[idx] = res.data.goal
    }
    // 更新当前树
    if (res.data.tree && currentTree.value) {
      currentTree.value = res.data.tree
    }
    return res.data
  }

  async function deleteGoal(goalId) {
    await api.delete(`/tree/goals/${goalId}`)
    goals.value = goals.value.filter(g => g.id !== goalId)
  }

  return {
    trees,
    currentTree,
    goals,
    weather,
    tomorrowWeather,
    fetchTrees,
    fetchTree,
    createTree,
    waterTree,
    fetchWeather,
    createGoal,
    completeGoal,
    deleteGoal
  }
})
