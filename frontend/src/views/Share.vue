<template>
  <div class="share-page">
    <nav class="navbar">
      <div class="nav-brand">
        <span class="logo">🌱</span>
        <span>成长之树</span>
      </div>
      <div class="nav-links">
        <router-link to="/" class="nav-link">首页</router-link>
        <router-link to="/garden" class="nav-link">我的花园</router-link>
        <router-link to="/share" class="nav-link active">成长广场</router-link>
        <router-link to="/profile" class="nav-link">个人中心</router-link>
      </div>
      <div class="nav-user">
        <span>{{ authStore.user?.username }}</span>
      </div>
    </nav>

    <main class="main-content">
      <div class="container">
        <div class="share-header">
          <h1>🏆 成长广场</h1>
          <button @click="showShareModal = true" class="btn btn-primary">
            分享成就
          </button>
        </div>

        <div class="share-content">
          <!-- 标签页 -->
          <div class="tabs">
            <button 
              class="tab" 
              :class="{ active: activeTab === 'feed' }"
              @click="activeTab = 'feed'"
            >
              最新动态
            </button>
            <button 
              class="tab" 
              :class="{ active: activeTab === 'ranking' }"
              @click="switchToRanking"
            >
              排行榜
            </button>
            <button 
              class="tab" 
              :class="{ active: activeTab === 'my' }"
              @click="activeTab = 'my'"
            >
              我的分享
            </button>
          </div>

          <!-- 动态列表 -->
          <div v-if="activeTab === 'feed'" class="shares-grid">
            <div v-for="share in shares" :key="share.id" class="share-card card">
              <div class="share-header">
                <div class="author-avatar">{{ share.author?.avatar || '👤' }}</div>
                <div class="author-info">
                  <span class="author-name">{{ share.author?.username }}</span>
                  <span class="share-time">{{ formatTime(share.created_at) }}</span>
                </div>
                <span v-if="share.tree" class="share-badge">
                  {{ share.tree.status_icon }} {{ share.tree.status_name }}
                </span>
              </div>
              
              <h3 class="share-title">{{ share.title }}</h3>
              <p class="share-content-text">{{ share.content }}</p>
              
              <div class="share-tree" v-if="share.tree">
                <span class="tree-icon">{{ share.tree.status_icon }}</span>
                <span class="tree-level">Lv.{{ share.tree.level }} {{ share.tree.name }}</span>
              </div>
              
              <div class="share-actions">
                <button @click="toggleLike(share)" class="action-btn" :class="{ liked: share.is_liked }">
                  ❤️ {{ share.like_count }}
                </button>
                <button @click="viewComments(share)" class="action-btn">
                  💬 {{ share.comment_count }}
                </button>
              </div>
            </div>
          </div>

          <!-- 排行榜 -->
          <div v-if="activeTab === 'ranking'" class="ranking-list">
            <div v-for="(item, index) in ranking" :key="item.id" class="ranking-item card">
              <div class="rank-badge" :class="`rank-${index + 1}`">
                {{ index === 0 ? '🥇' : index === 1 ? '🥈' : index === 2 ? '🥉' : index + 1 }}
              </div>
              <div class="ranking-info">
                <span class="ranking-title">{{ item.title }}</span>
                <span class="ranking-author">by {{ item.author?.username }}</span>
              </div>
              <div class="ranking-likes">
                ❤️ {{ item.like_count }}
              </div>
            </div>
          </div>

          <!-- 我的分享 -->
          <div v-if="activeTab === 'my'" class="shares-grid">
            <div v-for="share in myShares" :key="share.id" class="share-card card">
              <h3 class="share-title">{{ share.title }}</h3>
              <p class="share-content-text">{{ share.content }}</p>
              <div class="share-actions">
                <button @click="deleteShare(share.id)" class="action-btn danger">删除</button>
              </div>
            </div>
            <div v-if="myShares.length === 0" class="empty-state">
              还没有分享过成就，快去分享你的成长吧！
            </div>
          </div>
        </div>
      </div>
    </main>

    <!-- 分享弹窗 -->
    <div v-if="showShareModal" class="modal-overlay" @click.self="showShareModal = false">
      <div class="modal card">
        <h3>分享成就</h3>
        <form @submit.prevent="handleShare">
          <div class="form-group">
            <label class="form-label">标题</label>
            <input v-model="shareForm.title" type="text" class="input" placeholder="分享的标题" required>
          </div>
          <div class="form-group">
            <label class="form-label">内容</label>
            <textarea v-model="shareForm.content" class="input" placeholder="分享你的成长故事..."></textarea>
          </div>
          <div class="modal-actions">
            <button type="button" @click="showShareModal = false" class="btn btn-outline">取消</button>
            <button type="submit" class="btn btn-primary">发布</button>
          </div>
        </form>
      </div>
    </div>

    <!-- 评论弹窗 -->
    <div v-if="showCommentModal" class="modal-overlay" @click.self="showCommentModal = false">
      <div class="modal card comment-modal">
        <h3>评论</h3>
        <div class="comment-form">
          <input v-model="commentContent" type="text" class="input" placeholder="写下你的评论...">
          <button @click="submitComment" class="btn btn-primary">发送</button>
        </div>
        <div class="comments-list">
          <div v-for="comment in currentComments" :key="comment.id" class="comment-item">
            <div class="comment-avatar">{{ comment.user?.avatar || '👤' }}</div>
            <div class="comment-body">
              <span class="comment-author">{{ comment.user?.username }}</span>
              <p class="comment-text">{{ comment.content }}</p>
            </div>
          </div>
        </div>
        <button @click="showCommentModal = false" class="close-btn">×</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useShareStore } from '@/stores/share'

const authStore = useAuthStore()
const shareStore = useShareStore()

const activeTab = ref('feed')
const shares = ref([])
const ranking = ref([])
const myShares = ref([])

const showShareModal = ref(false)
const showCommentModal = ref(false)
const shareForm = ref({ title: '', content: '' })
const commentContent = ref('')
const currentShareId = ref(null)
const currentComments = ref([])

onMounted(async () => {
  await loadShares()
})

async function loadShares() {
  const data = await shareStore.fetchShares()
  shares.value = data.shares
}

async function switchToRanking() {
  activeTab.value = 'ranking'
  ranking.value = await shareStore.fetchRanking()
}

async function handleShare() {
  await shareStore.createShare(shareForm.value)
  showShareModal.value = false
  shareForm.value = { title: '', content: '' }
  await loadShares()
}

async function toggleLike(share) {
  const res = await shareStore.toggleLike(share.id)
  share.like_count = res.like_count
  share.is_liked = res.liked
}

async function viewComments(share) {
  currentShareId.value = share.id
  const data = await shareStore.fetchShareDetail(share.id)
  currentComments.value = data.comments
  showCommentModal.value = true
}

async function submitComment() {
  if (!commentContent.value.trim()) return
  await shareStore.addComment(currentShareId.value, commentContent.value)
  commentContent.value = ''
  const data = await shareStore.fetchShareDetail(currentShareId.value)
  currentComments.value = data.comments
}

async function deleteShare(id) {
  if (confirm('确定要删除这条分享吗？')) {
    await shareStore.deleteShare(id)
    myShares.value = myShares.value.filter(s => s.id !== id)
  }
}

function formatTime(time) {
  if (!time) return ''
  const date = new Date(time)
  const now = new Date()
  const diff = now - date
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return Math.floor(diff / 60000) + '分钟前'
  if (diff < 86400000) return Math.floor(diff / 3600000) + '小时前'
  return date.toLocaleDateString('zh-CN')
}
</script>

<style scoped>
.share-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 40px;
  background: rgba(255, 255, 255, 0.95);
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 20px;
  font-weight: 600;
}

.nav-links {
  display: flex;
  gap: 8px;
}

.nav-link {
  padding: 8px 16px;
  color: #6b7280;
  text-decoration: none;
  border-radius: 8px;
}

.nav-link:hover, .nav-link.active {
  color: #667eea;
  background: rgba(102, 126, 234, 0.1);
}

.main-content {
  padding: 40px 0;
}

.container {
  max-width: 800px;
  margin: 0 auto;
  padding: 0 20px;
}

.share-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.share-header h1 {
  color: white;
  font-size: 28px;
}

.tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 24px;
  background: rgba(255, 255, 255, 0.2);
  padding: 4px;
  border-radius: 12px;
}

.tab {
  flex: 1;
  padding: 10px;
  background: transparent;
  border: none;
  color: rgba(255, 255, 255, 0.7);
  cursor: pointer;
  border-radius: 8px;
  font-weight: 500;
}

.tab.active {
  background: white;
  color: #667eea;
}

.shares-grid {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.share-card {
  padding: 20px;
}

.share-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.author-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #f3f4f6;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}

.author-info {
  flex: 1;
}

.author-name {
  display: block;
  font-weight: 600;
}

.share-time {
  font-size: 12px;
  color: #6b7280;
}

.share-badge {
  padding: 4px 8px;
  background: #ecfdf5;
  color: #059669;
  border-radius: 12px;
  font-size: 12px;
}

.share-title {
  font-size: 18px;
  margin-bottom: 8px;
}

.share-content-text {
  color: #4b5563;
  margin-bottom: 16px;
  line-height: 1.6;
}

.share-tree {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px;
  background: #f9fafb;
  border-radius: 12px;
  margin-bottom: 16px;
}

.tree-icon {
  font-size: 32px;
}

.share-actions {
  display: flex;
  gap: 16px;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 8px 16px;
  background: #f3f4f6;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s;
}

.action-btn:hover {
  background: #e5e7eb;
}

.action-btn.liked {
  background: #fef2f2;
  color: #ef4444;
}

.action-btn.danger {
  color: #ef4444;
}

.ranking-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.ranking-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
}

.rank-badge {
  font-size: 24px;
}

.ranking-info {
  flex: 1;
}

.ranking-title {
  display: block;
  font-weight: 600;
}

.ranking-author {
  font-size: 12px;
  color: #6b7280;
}

.ranking-likes {
  font-weight: 600;
  color: #ef4444;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #6b7280;
  background: white;
  border-radius: 16px;
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  width: 100%;
  max-width: 500px;
  padding: 32px;
}

.modal h3 {
  margin-bottom: 24px;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
}

.comment-modal {
  max-height: 80vh;
  overflow-y: auto;
}

.comment-form {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
}

.comment-form .input {
  flex: 1;
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.comment-item {
  display: flex;
  gap: 12px;
}

.comment-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #f3f4f6;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
}

.comment-body {
  flex: 1;
}

.comment-author {
  font-weight: 600;
  font-size: 14px;
}

.comment-text {
  margin-top: 4px;
  color: #4b5563;
}

.close-btn {
  position: absolute;
  top: 16px;
  right: 16px;
  width: 32px;
  height: 32px;
  border: none;
  background: #f3f4f6;
  border-radius: 50%;
  font-size: 20px;
  cursor: pointer;
}
</style>
