<template>
  <div class="dashboard">
    <nav class="navbar">
      <div class="nav-brand">
        <span class="logo">🌱</span>
        <span>成长之树</span>
      </div>
      <div class="nav-links">
        <router-link to="/" class="nav-link active">首页</router-link>
        <router-link to="/garden" class="nav-link">我的花园</router-link>
        <router-link to="/share" class="nav-link">成长广场</router-link>
        <router-link to="/profile" class="nav-link">个人中心</router-link>
      </div>
      <div class="nav-user">
        <span>{{ authStore.user?.username }}</span>
        <button @click="handleLogout" class="btn btn-outline btn-sm">退出</button>
      </div>
    </nav>

    <main class="main-content">
      <div class="container">
        <!-- 天气卡片 -->
        <div class="weather-card card" v-if="weather">
          <div class="weather-info">
            <span class="weather-icon">{{ weather.icon }}</span>
            <div class="weather-text">
              <span class="weather-name">{{ weather.name }}</span>
              <span class="weather-effect">{{ weather.description }}</span>
            </div>
          </div>
          <div class="weather-tomorrow">
            明日: {{ tomorrowWeather?.icon }} {{ tomorrowWeather?.name }}
          </div>
        </div>

        <!-- 统计概览 -->
        <div class="stats-grid">
          <div class="stat-card card">
            <div class="stat-icon">🌳</div>
            <div class="stat-info">
              <span class="stat-value">{{ stats.treeCount }}</span>
              <span class="stat-label">我的树</span>
            </div>
          </div>
          <div class="stat-card card">
            <div class="stat-icon">⭐</div>
            <div class="stat-info">
              <span class="stat-value">{{ stats.totalExp }}</span>
              <span class="stat-label">总经验</span>
            </div>
          </div>
          <div class="stat-card card">
            <div class="stat-icon">🔥</div>
            <div class="stat-info">
              <span class="stat-value">{{ stats.maxStreak }}</span>
              <span class="stat-label">最长连续</span>
            </div>
          </div>
          <div class="stat-card card">
            <div class="stat-icon">✅</div>
            <div class="stat-info">
              <span class="stat-value">{{ stats.totalCheckins }}</span>
              <span class="stat-label">打卡次数</span>
            </div>
          </div>
        </div>

        <div class="content-grid">
          <!-- 今日习惯打卡 -->
          <div class="card habits-section">
            <div class="card-header">
              <h3>📋 今日打卡</h3>
              <button @click="showHabitModal = true" class="btn btn-primary btn-sm">+ 新习惯</button>
            </div>
            <div class="habits-list">
              <div 
                v-for="habit in todayHabits" 
                :key="habit.id" 
                class="habit-item"
                :class="{ checked: habit.checked_today }"
              >
                <div class="habit-info">
                  <span class="habit-title">{{ habit.title }}</span>
                  <span class="habit-streak">🔥 {{ habit.current_streak }}天</span>
                </div>
                <button 
                  @click="handleCheckin(habit)" 
                  class="checkin-btn"
                  :disabled="habit.checked_today"
                >
                  {{ habit.checked_today ? '✓' : '打卡' }}
                </button>
              </div>
              <div v-if="todayHabits.length === 0" class="empty-state">
                还没有习惯，添加一个开始成长吧！
              </div>
            </div>
          </div>

          <!-- 快速操作 -->
          <div class="card actions-section">
            <div class="card-header">
              <h3>⚡ 快速操作</h3>
            </div>
            <div class="action-buttons">
              <button @click="showTreeModal = true" class="action-btn">
                <span class="action-icon">🌱</span>
                <span>种植新树</span>
              </button>
              <router-link to="/garden" class="action-btn">
                <span class="action-icon">🌻</span>
                <span>进入花园</span>
              </router-link>
              <router-link to="/share" class="action-btn">
                <span class="action-icon">🏆</span>
                <span>分享成就</span>
              </router-link>
            </div>
          </div>
        </div>

        <!-- 我的树列表 -->
        <div class="card trees-section">
          <div class="card-header">
            <h3>🌳 我的成长树</h3>
          </div>
          <div class="trees-grid">
            <router-link 
              v-for="tree in trees" 
              :key="tree.id" 
              :to="`/tree/${tree.id}`"
              class="tree-card"
            >
              <div class="tree-icon">{{ tree.status_icon }}</div>
              <div class="tree-info">
                <span class="tree-name">{{ tree.name }}</span>
                <span class="tree-level">Lv.{{ tree.level }} {{ tree.status_name }}</span>
              </div>
              <div class="tree-exp">
                <div class="exp-bar">
                  <div class="exp-progress" :style="{ width: getExpPercent(tree) + '%' }"></div>
                </div>
                <span class="exp-text">{{ tree.experience }} / {{ getNextLevelExp(tree.level) }}</span>
              </div>
            </router-link>
          </div>
        </div>
      </div>
    </main>

    <!-- 添加习惯弹窗 -->
    <div v-if="showHabitModal" class="modal-overlay" @click.self="showHabitModal = false">
      <div class="modal card">
        <h3>添加新习惯</h3>
        <form @submit.prevent="handleCreateHabit">
          <div class="form-group">
            <label class="form-label">习惯名称</label>
            <input v-model="habitForm.title" type="text" class="input" placeholder="如：每天阅读30分钟" required>
          </div>
          <div class="form-group">
            <label class="form-label">描述（可选）</label>
            <textarea v-model="habitForm.description" class="input" placeholder="描述你的习惯..."></textarea>
          </div>
          <div class="modal-actions">
            <button type="button" @click="showHabitModal = false" class="btn btn-outline">取消</button>
            <button type="submit" class="btn btn-primary">添加</button>
          </div>
        </form>
      </div>
    </div>

    <!-- 添加树弹窗 -->
    <div v-if="showTreeModal" class="modal-overlay" @click.self="showTreeModal = false">
      <div class="modal card">
        <h3>种植新树</h3>
        <form @submit.prevent="handleCreateTree">
          <div class="form-group">
            <label class="form-label">树名称</label>
            <input v-model="treeForm.name" type="text" class="input" placeholder="如：2024年目标树" required>
          </div>
          <div class="modal-actions">
            <button type="button" @click="showTreeModal = false" class="btn btn-outline">取消</button>
            <button type="submit" class="btn btn-primary">种植</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useTreeStore } from '@/stores/tree'
import { useHabitStore } from '@/stores/habit'
import api from '@/api'

const router = useRouter()
const authStore = useAuthStore()
const treeStore = useTreeStore()
const habitStore = useHabitStore()

const weather = ref(null)
const tomorrowWeather = ref(null)
const stats = ref({ treeCount: 0, totalExp: 0, maxStreak: 0, totalCheckins: 0 })
const trees = ref([])
const todayHabits = ref([])

const showHabitModal = ref(false)
const showTreeModal = ref(false)

const habitForm = ref({ title: '', description: '' })
const treeForm = ref({ name: '' })

onMounted(async () => {
  await loadData()
})

async function loadData() {
  try {
    // 获取天气
    const weatherRes = await api.get('/weather')
    weather.value = weatherRes.data.weather
    tomorrowWeather.value = weatherRes.data.tomorrow

    // 获取统计
    const statsRes = await api.get('/user/stats')
    stats.value = {
      treeCount: statsRes.data.tree_count,
      totalExp: statsRes.data.total_experience,
      maxStreak: statsRes.data.max_streak,
      totalCheckins: statsRes.data.total_checkins
    }
    trees.value = statsRes.data.trees

    // 获取今日习惯
    todayHabits.value = await habitStore.fetchTodayHabits()
  } catch (e) {
    console.error('加载数据失败:', e)
  }
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
}

async function handleCheckin(habit) {
  try {
    await habitStore.checkin(habit.id)
    await loadData()
  } catch (e) {
    alert('打卡失败')
  }
}

async function handleCreateHabit() {
  try {
    await habitStore.createHabit(habitForm.value)
    showHabitModal.value = false
    habitForm.value = { title: '', description: '' }
    await loadData()
  } catch (e) {
    alert('添加失败')
  }
}

async function handleCreateTree() {
  try {
    await treeStore.createTree(treeForm.value)
    showTreeModal.value = false
    treeForm.value = { name: '' }
    await loadData()
  } catch (e) {
    alert('创建失败')
  }
}

function getExpPercent(tree) {
  const thresholds = [0, 100, 300, 600, 1000, 1500, 2100, 2800, 3600, 4500]
  const current = tree.experience
  const currentLevel = tree.level
  const currentThreshold = thresholds[currentLevel - 1] || 0
  const nextThreshold = thresholds[currentLevel] || thresholds[thresholds.length - 1]
  const percent = ((current - currentThreshold) / (nextThreshold - currentThreshold)) * 100
  return Math.min(100, Math.max(0, percent))
}

function getNextLevelExp(level) {
  const thresholds = [0, 100, 300, 600, 1000, 1500, 2100, 2800, 3600, 4500]
  return thresholds[level] || thresholds[thresholds.length - 1]
}
</script>

<style scoped>
.dashboard {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 40px;
  background: rgba(255, 255, 255, 0.95);
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 20px;
  font-weight: 600;
  color: #1f2937;
}

.nav-brand .logo {
  font-size: 28px;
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
  transition: all 0.2s;
}

.nav-link:hover, .nav-link.active {
  color: #667eea;
  background: rgba(102, 126, 234, 0.1);
}

.nav-user {
  display: flex;
  align-items: center;
  gap: 16px;
}

.btn-sm {
  padding: 6px 12px;
  font-size: 12px;
}

.main-content {
  padding: 40px 0;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.weather-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
}

.weather-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.weather-icon {
  font-size: 48px;
}

.weather-name {
  font-size: 20px;
  font-weight: 600;
  display: block;
}

.weather-effect {
  color: #92400e;
  font-size: 14px;
}

.weather-tomorrow {
  color: #92400e;
  font-size: 14px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 20px;
}

.stat-icon {
  font-size: 36px;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  display: block;
}

.stat-label {
  color: #6b7280;
  font-size: 14px;
}

.content-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 24px;
  margin-bottom: 24px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.card-header h3 {
  font-size: 18px;
}

.habits-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.habit-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #f9fafb;
  border-radius: 12px;
  transition: all 0.2s;
}

.habit-item.checked {
  background: rgba(16, 185, 129, 0.1);
}

.habit-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.habit-title {
  font-weight: 500;
}

.habit-streak {
  font-size: 12px;
  color: #f59e0b;
}

.checkin-btn {
  padding: 8px 20px;
  background: #10b981;
  color: white;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.2s;
}

.checkin-btn:hover:not(:disabled) {
  background: #059669;
  transform: scale(1.05);
}

.checkin-btn:disabled {
  background: #d1d5db;
  cursor: default;
}

.action-buttons {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: #f9fafb;
  border: none;
  border-radius: 12px;
  cursor: pointer;
  text-decoration: none;
  color: #1f2937;
  font-size: 14px;
  transition: all 0.2s;
}

.action-btn:hover {
  background: rgba(102, 126, 234, 0.1);
  transform: translateX(4px);
}

.action-icon {
  font-size: 24px;
}

.trees-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.tree-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
  border-radius: 16px;
  text-decoration: none;
  color: inherit;
  transition: all 0.2s;
}

.tree-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
}

.tree-icon {
  font-size: 48px;
}

.tree-name {
  font-weight: 600;
  display: block;
}

.tree-level {
  font-size: 12px;
  color: #059669;
}

.tree-exp {
  flex: 1;
}

.exp-bar {
  height: 8px;
  background: rgba(0, 0, 0, 0.1);
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 4px;
}

.exp-progress {
  height: 100%;
  background: linear-gradient(90deg, #10b981 0%, #34d399 100%);
  border-radius: 4px;
  transition: width 0.3s;
}

.exp-text {
  font-size: 12px;
  color: #6b7280;
}

.empty-state {
  text-align: center;
  padding: 40px;
  color: #6b7280;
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
  .navbar {
    flex-wrap: wrap;
    padding: 12px 20px;
  }
  
  .nav-links {
    order: 3;
    width: 100%;
    justify-content: center;
    margin-top: 12px;
  }
  
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .content-grid {
    grid-template-columns: 1fr;
  }
}
</style>
