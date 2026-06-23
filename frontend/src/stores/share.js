import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export const useShareStore = defineStore('share', () => {
  const shares = ref([])
  const currentShare = ref(null)
  const comments = ref([])
  const ranking = ref([])
  const myShares = ref([])

  async function fetchShares(page = 1) {
    const res = await api.get('/share', { params: { page } })
    shares.value = res.data.shares
    return res.data
  }

  async function fetchMyShares() {
    const res = await api.get('/share/my')
    myShares.value = res.data.shares
    return res.data.shares
  }

  async function createShare(data) {
    const res = await api.post('/share', data)
    shares.value.unshift(res.data.share)
    return res.data
  }

  async function fetchShareDetail(id) {
    const res = await api.get(`/share/${id}`)
    currentShare.value = res.data.share
    comments.value = res.data.comments
    return res.data
  }

  async function deleteShare(id) {
    await api.delete(`/share/${id}`)
    shares.value = shares.value.filter(s => s.id !== id)
    myShares.value = myShares.value.filter(s => s.id !== id)
  }

  async function toggleLike(id) {
    const res = await api.post(`/share/${id}/like`)
    // 更新列表中的点赞状态
    const idx = shares.value.findIndex(s => s.id === id)
    if (idx !== -1) {
      shares.value[idx].like_count = res.data.like_count
    }
    return res.data
  }

  async function addComment(shareId, content) {
    const res = await api.post(`/share/${shareId}/comment`, { content })
    comments.value.unshift(res.data.comment)
    // 更新分享的评论数
    const idx = shares.value.findIndex(s => s.id === shareId)
    if (idx !== -1) {
      shares.value[idx].comment_count++
    }
    return res.data
  }

  async function fetchRanking() {
    const res = await api.get('/share/ranking')
    ranking.value = res.data.ranking
    return res.data.ranking
  }

  return {
    shares,
    currentShare,
    comments,
    ranking,
    myShares,
    fetchShares,
    fetchMyShares,
    createShare,
    fetchShareDetail,
    deleteShare,
    toggleLike,
    addComment,
    fetchRanking
  }
})
