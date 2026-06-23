<template>
  <div class="profile-page">
    <nav class="navbar">
      <div class="nav-brand">
        <span class="logo">🌱</span>
        <span>成长之树</span>
      </div>
      <div class="nav-links">
        <router-link to="/" class="nav-link">首页</router-link>
        <router-link to="/garden" class="nav-link">我的花园</router-link>
        <router-link to="/share" class="nav-link">成长广场</router-link>
        <router-link to="/profile" class="nav-link active">个人中心</router-link>
      </div>
      <div class="nav-user">
        <span>{{ authStore.user?.username }}</span>
        <button @click="handleLogout" class="btn btn-outline btn-sm">退出</button>
      </div>
    </nav>

    <main class="main-content">
      <div class="container">
        <!-- 用户信息 -->
        <div class="profile-card card">
          <div class="profile-header">
            <div class="avatar">
              {{ authStore.user?.username?.charAt(0).toUpperCase() }}
            </div>
            <div class="profile-info">
              <h2>{{ authStore.user?.username }}</h2>
              <p>{{ authStore.user?.email }}</p>
            </div>
            <button @click="showEditModal = true" class="btn btn-outline">编辑资料</button>
          </div>
        </div>

        <!-- 统计卡片 -->
        <div class="stats-grid">
          <div class="stat-card card">
            <div class="stat-icon">🌳</div>
            <div class="stat-value">{{ stats.total_trees }}</div>
            <div class="stat-label">成长树</div>
          </div>
          <div class="stat-card card">
            <div class="stat-icon">⭐</div>
            <div class="stat-value">{{ stats.total_experience || 0 }}</div>
            <div class="stat-label">总经验</div>
          </div>
          <div class="stat-card card">
            <div class="stat-icon">🔥</div>
            <div class="stat-value">{{ stats.max_streak || 0 }}</div>
            <div class="stat-label">最长连续</div>
          </div>
          <div class="stat-card card">
            <div class="stat-icon">✅</div>
            <div class="stat-value">{{ stats.total_checkins || 0 }}</div>
            <div class="stat-label">打卡次数</div>
          </div>
        </div>

        <!-- 我的成就 -->
        <div class="achievements-section card">
          <h3>🏆 成就徽章</h3>
          <div class="achievements-grid">
            <div 
              v-for="achievement in achievements" 
              :key="achievement.id"
              class="achievement-item"
              :class="{ unlocked: achievement.unlocked }"
            >
              <span class="achievement-icon">{{ achievement.icon }}</span>
              <span class="achievement-name">{{ achievement.name }}</span>
            </div>
          </div>
        </div>

        <!-- 快速链接 -->
        <div class="quick-links card">
          <h3>⚡ 快捷入口</h3>
          <div class="links-grid">
            <router-link to="/garden" class="quick-link">
              <span class="link-icon">🌻</span>
              <span>我的花园</span>
            </router-link>
            <router-link to="/share" class="quick-link">
              <span class="link-icon">🏆</span>
              <span>成长广场</span>
            </router-link>
          </div>
        </div>
      </div>
    </main>

    <!-- 编辑资料弹窗 -->
    <div v-if="showEditModal" class="modal-overlay" @click.self="showEditModal = false">
      <div class="modal card">
        <h3>编辑资料</h3>
        <form @submit.prevent="handleUpdateProfile">
          <div class="form-group">
            <label class="form-label">用户名</label>
            <input v-model="editForm.username" type="text" class="input" required>
          </div>
          <div class="modal-actions">
            <button type="button" @click="showEditModal = false" class="btn btn-outline">取消</button>
            <button type="submit" class="btn btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import api from '@/api'

const router = useRouter()
const authStore = useAuthStore()

const stats = ref({})
const showEditModal = ref(false)
const editForm = ref({ username: '' })

const achievements = ref([
  { id: 1, icon: '🌰', name: '种子新手', unlocked: true },
  { id: 2, icon: '🌱', name: '发芽开始', unlocked: true },
  { id: 3, icon: '🌿', name: '幼苗成长', unlocked: false },
  { id: 4, icon: '🌳', name: '小树成材', unlocked: false },
  { id: 5, icon: '🔥', name: '7天连续', unlocked: false },
  { id: 6, icon: '⭐', name: '100经验', unlocked: false },
  { id: 7, icon: '🏆', name: '分享达人', unlocked: false },
  { id: 8, icon: '🌸', name: '开花结果', unlocked: false }
])

onMounted(async () => {
  await loadStats()
  editForm.value.username = authStore.user?.username
})

async function loadStats() {
  try {
    const res = await api.get('/user/stats')
    stats.value = res.data
    
    // 更新成就状态
    if (stats.value.total_experience >= 100) {
      achievements.value[5].unlocked = true
    }
    if (stats.value.max_streak >= 7) {
      achievements.value[4].unlocked = true
    }
  } catch (e) {
    console.error('加载统计失败:', e)
  }
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
}

async function handleUpdateProfile() {
  try {
    const res = await api.put('/user/profile', {
      username: editForm.value.username
    })
    authStore.user = res.data.user
    showEditModal.value = false
  } catch (e) {
    alert(e.response?.data?.error || '更新失败')
  }
}
</script>

<style scoped>
.profile-page {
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

.profile-card {
  margin-bottom: 24px;
}

.profile-header {
  display: flex;
  align-items: center;
  gap: 20px;
}

.avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-size: 32px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}

.profile-info {
  flex: 1;
}

.profile-info h2 {
  margin-bottom: 4px;
}

.profile-info p {
  color: #6b7280;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  text-align: center;
  padding: 24px;
}

.stat-icon {
  font-size: 32px;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
}

.stat-label {
  color: #6b7280;
  font-size: 14px;
}

.achievements-section {
  margin-bottom: 24px;
}

.achievements-section h3 {
  margin-bottom: 20px;
}

.achievements-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.achievement-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
  background: #f9fafb;
  border-radius: 12px;
  opacity: 0.4;
  filter: grayscale(100%);
  transition: all 0.3s;
}

.achievement-item.unlocked {
  opacity: 1;
  filter: none;
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
}

.achievement-icon {
  font-size: 36px;
  margin-bottom: 8px;
}

.achievement-name {
  font-size: 12px;
  text-align: center;
}

.quick-links h3 {
  margin-bottom: 20px;
}

.links-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.quick-link {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 20px;
  background: #f9fafb;
  border-radius: 12px;
  text-decoration: none;
  color: inherit;
  transition: all 0.2s;
}

.quick-link:hover {
  background: rgba(102, 126, 234, 0.1);
  transform: translateX(4px);
}

.link-icon {
  font-size: 28px;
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
  max-width: 400px;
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

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .achievements-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .profile-header {
    flex-direction: column;
    text-align: center;
  }
}
</style>
