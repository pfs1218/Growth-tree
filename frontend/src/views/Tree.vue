<template>
  <div class="tree-page">
    <nav class="navbar">
      <div class="nav-brand">
        <span class="logo">🌱</span>
        <span>成长之树</span>
      </div>
      <div class="nav-links">
        <router-link to="/" class="nav-link">首页</router-link>
        <router-link to="/garden" class="nav-link">我的花园</router-link>
        <router-link to="/share" class="nav-link">成长广场</router-link>
        <router-link to="/profile" class="nav-link">个人中心</router-link>
      </div>
      <div class="nav-user">
        <span>{{ authStore.user?.username }}</span>
      </div>
    </nav>

    <main class="main-content" v-if="tree">
      <div class="container">
        <!-- 树展示区 -->
        <div class="tree-showcase card">
          <div class="tree-visual">
            <div class="tree-icon">{{ tree.status_icon }}</div>
            <div class="tree-glow"></div>
          </div>
          <div class="tree-info">
            <h1>{{ tree.name }}</h1>
            <p class="tree-status">{{ tree.status_name }} · Lv.{{ tree.level }}</p>
          </div>
          
          <div class="tree-stats">
            <div class="stat">
              <div class="stat-bar">
                <div class="stat-fill health" :style="{ width: tree.health + '%' }"></div>
              </div>
              <span>健康 {{ tree.health }}%</span>
            </div>
            <div class="stat">
              <div class="stat-bar">
                <div class="stat-fill energy" :style="{ width: tree.energy + '%' }"></div>
              </div>
              <span>能量 {{ tree.energy }}%</span>
            </div>
            <div class="stat">
              <div class="stat-bar">
                <div class="stat-fill exp" :style="{ width: expPercent + '%' }"></div>
              </div>
              <span>经验 {{ tree.experience }} / {{ nextLevelExp }}</span>
            </div>
          </div>

          <button @click="handleWater" class="btn btn-success btn-large" :disabled="watering">
            💧 {{ watering ? '浇水中...' : '浇水' }}
          </button>
        </div>

        <!-- 目标列表 -->
        <div class="goals-section card">
          <div class="section-header">
            <h3>🎯 成长目标</h3>
            <button @click="showGoalModal = true" class="btn btn-primary btn-sm">+ 添加目标</button>
          </div>
          
          <div class="goals-list">
            <div 
              v-for="goal in goals" 
              :key="goal.id" 
              class="goal-item"
              :class="{ completed: goal.status === 'completed' }"
            >
              <div class="goal-checkbox" @click="completeGoal(goal)">
                <span v-if="goal.status === 'completed'">✓</span>
              </div>
              <div class="goal-info">
                <span class="goal-title">{{ goal.title }}</span>
                <span class="goal-desc">{{ goal.description }}</span>
              </div>
              <div class="goal-reward">
                +{{ goal.experience_reward }} exp
              </div>
              <button @click="deleteGoal(goal.id)" class="delete-btn">×</button>
            </div>
            
            <div v-if="goals.length === 0" class="empty-state">
              还没有目标，添加一个开始成长吧！
            </div>
          </div>
        </div>
      </div>
    </main>

    <!-- 添加目标弹窗 -->
    <div v-if="showGoalModal" class="modal-overlay" @click.self="showGoalModal = false">
      <div class="modal card">
        <h3>添加新目标</h3>
        <form @submit.prevent="handleCreateGoal">
          <div class="form-group">
            <label class="form-label">目标名称</label>
            <input v-model="goalForm.title" type="text" class="input" placeholder="如：完成项目文档" required>
          </div>
          <div class="form-group">
            <label class="form-label">描述（可选）</label>
            <textarea v-model="goalForm.description" class="input" placeholder="目标详情..."></textarea>
          </div>
          <div class="form-group">
            <label class="form-label">优先级</label>
            <select v-model="goalForm.priority" class="input">
              <option :value="1">高</option>
              <option :value="2">中</option>
              <option :value="3">低</option>
            </select>
          </div>
          <div class="modal-actions">
            <button type="button" @click="showGoalModal = false" class="btn btn-outline">取消</button>
            <button type="submit" class="btn btn-primary">添加</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useTreeStore } from '@/stores/tree'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const treeStore = useTreeStore()

const tree = ref(null)
const goals = ref([])
const watering = ref(false)
const showGoalModal = ref(false)
const goalForm = ref({ title: '', description: '', priority: 2 })

const LEVEL_THRESHOLDS = [0, 100, 300, 600, 1000, 1500, 2100, 2800, 3600, 4500]

const expPercent = computed(() => {
  if (!tree.value) return 0
  const level = tree.value.level
  const current = tree.value.experience
  const currentThreshold = LEVEL_THRESHOLDS[level - 1] || 0
  const nextThreshold = LEVEL_THRESHOLDS[level] || LEVEL_THRESHOLDS[LEVEL_THRESHOLDS.length - 1]
  return Math.min(100, ((current - currentThreshold) / (nextThreshold - currentThreshold)) * 100)
})

const nextLevelExp = computed(() => {
  if (!tree.value) return 0
  const nextLevel = tree.value.level + 1
  return LEVEL_THRESHOLDS[nextLevel] || LEVEL_THRESHOLDS[LEVEL_THRESHOLDS.length - 1]
})

onMounted(async () => {
  await loadTree()
})

async function loadTree() {
  try {
    const data = await treeStore.fetchTree(route.params.id)
    tree.value = data.tree
    goals.value = data.goals
  } catch (e) {
    router.push('/')
  }
}

async function handleWater() {
  watering.value = true
  try {
    const res = await treeStore.waterTree(tree.value.id)
    tree.value = res.tree
    alert(res.message)
  } catch (e) {
    alert(e.response?.data?.error || '浇水失败')
  } finally {
    watering.value = false
  }
}

async function handleCreateGoal() {
  try {
    await treeStore.createGoal(tree.value.id, goalForm.value)
    showGoalModal.value = false
    goalForm.value = { title: '', description: '', priority: 2 }
    await loadTree()
  } catch (e) {
    alert('添加失败')
  }
}

async function completeGoal(goal) {
  if (goal.status === 'completed') return
  try {
    const res = await treeStore.completeGoal(goal.id)
    tree.value = res.tree
    await loadTree()
    alert(res.message)
  } catch (e) {
    alert('完成失败')
  }
}

async function deleteGoal(id) {
  if (!confirm('确定要删除这个目标吗？')) return
  try {
    await treeStore.deleteGoal(id)
    await loadTree()
  } catch (e) {
    alert('删除失败')
  }
}
</script>

<style scoped>
.tree-page {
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

.tree-showcase {
  text-align: center;
  padding: 40px;
  background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
}

.tree-visual {
  position: relative;
  display: inline-block;
  margin-bottom: 24px;
}

.tree-icon {
  font-size: 120px;
  filter: drop-shadow(0 10px 20px rgba(0, 0, 0, 0.2));
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.tree-glow {
  position: absolute;
  bottom: -20px;
  left: 50%;
  transform: translateX(-50%);
  width: 100px;
  height: 20px;
  background: radial-gradient(ellipse, rgba(16, 185, 129, 0.3) 0%, transparent 70%);
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { transform: translateX(-50%) scale(1); opacity: 0.5; }
  50% { transform: translateX(-50%) scale(1.2); opacity: 0.8; }
}

.tree-info h1 {
  font-size: 28px;
  margin-bottom: 8px;
}

.tree-status {
  color: #059669;
  font-size: 16px;
}

.tree-stats {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin: 32px 0;
  text-align: left;
  max-width: 300px;
  margin-left: auto;
  margin-right: auto;
}

.stat {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.stat-bar {
  height: 12px;
  background: rgba(0, 0, 0, 0.1);
  border-radius: 6px;
  overflow: hidden;
}

.stat-fill {
  height: 100%;
  border-radius: 6px;
  transition: width 0.5s ease;
}

.stat-fill.health {
  background: linear-gradient(90deg, #ef4444 0%, #f87171 100%);
}

.stat-fill.energy {
  background: linear-gradient(90deg, #10b981 0%, #34d399 100%);
}

.stat-fill.exp {
  background: linear-gradient(90deg, #f59e0b 0%, #fbbf24 100%);
}

.stat span {
  font-size: 12px;
  color: #6b7280;
}

.btn-large {
  padding: 16px 48px;
  font-size: 18px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h3 {
  font-size: 18px;
}

.goals-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.goal-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  background: #f9fafb;
  border-radius: 12px;
  transition: all 0.2s;
}

.goal-item.completed {
  opacity: 0.6;
  background: rgba(16, 185, 129, 0.1);
}

.goal-checkbox {
  width: 28px;
  height: 28px;
  border: 2px solid #d1d5db;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
}

.goal-item.completed .goal-checkbox {
  background: #10b981;
  border-color: #10b981;
  color: white;
}

.goal-checkbox:hover {
  border-color: #10b981;
}

.goal-info {
  flex: 1;
}

.goal-title {
  display: block;
  font-weight: 500;
}

.goal-desc {
  font-size: 12px;
  color: #6b7280;
}

.goal-reward {
  padding: 4px 12px;
  background: #fef3c7;
  color: #92400e;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.delete-btn {
  width: 24px;
  height: 24px;
  border: none;
  background: transparent;
  color: #9ca3af;
  cursor: pointer;
  font-size: 18px;
}

.delete-btn:hover {
  color: #ef4444;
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
</style>
