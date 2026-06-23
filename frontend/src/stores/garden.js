import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export const useGardenStore = defineStore('garden', () => {
  const garden = ref(null)
  const trees = ref([])
  const backgrounds = ref([])

  async function fetchGarden() {
    const res = await api.get('/garden')
    garden.value = res.data.garden
    trees.value = res.data.trees
    return res.data
  }

  async function updateLayout(layoutJson) {
    const res = await api.put('/garden/layout', { layout_json: layoutJson })
    garden.value = res.data.garden
    return res.data
  }

  async function updateBackground(background) {
    const res = await api.put('/garden/background', { background })
    garden.value = res.data.garden
    return res.data
  }

  async function updateTreePositions(positions) {
    const res = await api.put('/garden/positions', { positions })
    trees.value = res.data.trees
    return res.data
  }

  async function fetchBackgrounds() {
    const res = await api.get('/garden/backgrounds')
    backgrounds.value = res.data.backgrounds
    return res.data.backgrounds
  }

  return {
    garden,
    trees,
    backgrounds,
    fetchGarden,
    updateLayout,
    updateBackground,
    updateTreePositions,
    fetchBackgrounds
  }
})
