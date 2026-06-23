<template>
  <div class="garden-page">
    <nav class="navbar">
      <div class="nav-brand">
        <span class="logo">🌱</span>
        <span>成长之树</span>
      </div>
      <div class="nav-links">
        <router-link to="/" class="nav-link">首页</router-link>
        <router-link to="/garden" class="nav-link active">我的花园</router-link>
        <router-link to="/share" class="nav-link">成长广场</router-link>
        <router-link to="/profile" class="nav-link">个人中心</router-link>
      </div>
      <div class="nav-user">
        <span>{{ authStore.user?.username }}</span>
      </div>
    </nav>

    <main class="main-content">
      <div class="container">
        <div class="garden-header">
          <h1>🌻 我的花园</h1>
          <div class="garden-actions">
            <select v-model="selectedBackground" @change="changeBackground" class="bg-select">
              <option v-for="bg in backgrounds" :key="bg.id" :value="bg.id">
                {{ bg.preview }} {{ bg.name }}
              </option>
            </select>
            <button @click="showTreeModal = true" class="btn btn-primary">
              🌱 种植新树
            </button>
          </div>
        </div>

        <!-- 花园区域 -->
        <div class="garden-area" :class="garden?.background">
          <div class="garden-ground"></div>
          
          <div 
            v-for="tree in trees" 
            :key="tree.id" 
            class="garden-tree"
            :style="{ left: tree.position_x + 'px', top: tree.position_y + 'px' }"
            @click="selectTree(tree)"
          >
            <div class="tree-visual">
              {{ tree.status_icon }}
            </div>
            <div class="tree-label">
              <span class="tree-name">{{ tree.name }}</span>
              <span class="tree-level">Lv.{{ tree.level }}</span>
            </div>
          </div>

          <div v-if="trees.length === 0" class="garden-empty">
            <div class="empty-icon">🌰</div>
            <p>花园空空如也，快去种植你的第一棵树吧！</p>
          </div>
        </div>

        <!-- 统计信息 -->
        <div class="garden-stats">
          <div class="stat-item">
            <span class="stat-icon">🌳</span>
            <span class="stat-value">{{ trees.length }}</span>
            <span class="stat-label">树木数量</span>
          </div>
          <div class="stat-item">
            <span class="stat-icon">⭐</span>
            <span class="stat-value">{{ totalExp }}</span>
            <span class="stat-label">总经验值</span>
          </div>
        </div>
      </div>
    </main>

    <!-- 种植新树弹窗 -->
    <div v-if="showTreeModal" class="modal-overlay" @click.self="showTreeModal = false">
      <div class="modal card">
        <h3>🌱 种植新树</h3>
        <form @submit.prevent="handleCreateTree">
          <div class="form-group">
            <label class="form-label">树名称</label>
            <input v-model="treeForm.name" type="text" class="input" placeholder="给你的树起个名字" required>
          </div>
          <div class="modal-actions">
            <button type="button" @click="showTreeModal = false" class="btn btn-outline">取消</button>
            <button type="submit" class="btn btn-primary">种植</button>
          </div>
        </form>
      </div>
    </div>

    <!-- 树详情弹窗 -->
    <div v-if="selectedTree" class="modal-overlay" @click.self="selectedTree = null">
      <div class="modal card tree-detail-modal">
        <div class="tree-detail-header">
          <div class="tree-detail-icon">{{ selectedTree.status_icon }}</div>
          <div class="tree-detail-info">
            <h3>{{ selectedTree.name }}</h3>
            <p>Lv.{{ selectedTree.level }} {{ selectedTree.status_name }}</p>
          </div>
        </div>
        
        <div class="tree-stats">
          <div class="tree-stat">
            <span class="label">经验值</span>
            <span class="value">{{ selectedTree.experience }}</span>
          </div>
          <div class="tree-stat">
            <span class="label">健康值</span>
            <span class="value">{{ selectedTree.health }}</span>
          </div>
          <div class="tree-stat">
            <span class="label">能量值</span>
            <span class="value">{{ selectedTree.energy }}</span>
          </div>
        </div>

        <div class="tree-actions">
          <button @click="waterTree(selectedTree)" class="btn btn-success">💧 浇水</button>
          <router-link :to="`/tree/${selectedTree.id}`" class="btn btn-primary">查看详情</router-link>
        </div>

        <button @click="selectedTree = null" class="close-btn">×</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useGardenStore } from '@/stores/garden'
import { useTreeStore } from '@/stores/tree'

const authStore = useAuthStore()
const gardenStore = useGardenStore()
const treeStore = useTreeStore()

const garden = ref(null)
const trees = ref([])
const backgrounds = ref([])
const selectedBackground = ref('')
const selectedTree = ref(null)
const showTreeModal = ref(false)
const treeForm = ref({ name: '' })

const totalExp = computed(() => trees.value.reduce((sum, t) => sum + t.experience, 0))

onMounted(async () => {
  await loadData()
})

async function loadData() {
  const data = await gardenStore.fetchGarden()
  garden.value = data.garden
  trees.value = data.trees
  selectedBackground.value = garden.value?.background || 'meadow'
  
  backgrounds.value = await gardenStore.fetchBackgrounds()
}

async function changeBackground() {
  await gardenStore.updateBackground(selectedBackground.value)
}

async function handleCreateTree() {
  await treeStore.createTree(treeForm.value)
  showTreeModal.value = false
  treeForm.value = { name: '' }
  await loadData()
}

function selectTree(tree) {
  selectedTree.value = tree
}

async function waterTree(tree) {
  try {
    await treeStore.waterTree(tree.id)
    await loadData()
    selectedTree.value = null
  } catch (e) {
    alert(e.response?.data?.error || '浇水失败')
  }
}
</script>

<style scoped>
.garden-page {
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
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.garden-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.garden-header h1 {
  color: white;
  font-size: 28px;
}

.garden-actions {
  display: flex;
  gap: 12px;
}

.bg-select {
  padding: 10px 16px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
}

.garden-area {
  position: relative;
  height: 500px;
  border-radius: 20px;
  overflow: hidden;
  margin-bottom: 24px;
}

.garden-area.meadow {
  background: linear-gradient(180deg, #87ceeb 0%, #98d8c8 50%, #90b77d 100%);
}

.garden-area.beach {
  background: linear-gradient(180deg, #87ceeb 0%, #ffe4b5 50%, #f4a460 100%);
}

.garden-area.mountain {
  background: linear-gradient(180deg, #87ceeb 0%, #c9b896 50%, #6b8e23 100%);
}

.garden-area.forest {
  background: linear-gradient(180deg, #87ceeb 0%, #228b22 50%, #006400 100%);
}

.garden-area.desert {
  background: linear-gradient(180deg, #87ceeb 0%, #f5deb3 50%, #deb887 100%);
}

.garden-ground {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 150px;
  background: linear-gradient(180deg, transparent 0%, rgba(139, 90, 43, 0.3) 100%);
}

.garden-tree {
  position: absolute;
  display: flex;
  flex-direction: column;
  align-items: center;
  cursor: pointer;
  transition: transform 0.2s;
}

.garden-tree:hover {
  transform: scale(1.1);
}

.tree-visual {
  font-size: 64px;
  filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.2));
  animation: sway 3s ease-in-out infinite;
}

@keyframes sway {
  0%, 100% { transform: rotate(-2deg); }
  50% { transform: rotate(2deg); }
}

.tree-label {
  background: rgba(255, 255, 255, 0.9);
  padding: 4px 12px;
  border-radius: 12px;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.tree-name {
  display: block;
  font-weight: 600;
  font-size: 14px;
}

.tree-level {
  font-size: 12px;
  color: #6b7280;
}

.garden-empty {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  color: white;
}

.empty-icon {
  font-size: 80px;
  margin-bottom: 16px;
  opacity: 0.8;
}

.garden-stats {
  display: flex;
  gap: 24px;
  justify-content: center;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 8px;
  background: white;
  padding: 16px 24px;
  border-radius: 16px;
}

.stat-icon {
  font-size: 24px;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
}

.stat-label {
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

.tree-detail-modal {
  position: relative;
}

.tree-detail-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.tree-detail-icon {
  font-size: 64px;
}

.tree-detail-info h3 {
  margin-bottom: 4px;
}

.tree-detail-info p {
  color: #6b7280;
}

.tree-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 24px;
}

.tree-stat {
  text-align: center;
  padding: 12px;
  background: #f9fafb;
  border-radius: 12px;
}

.tree-stat .label {
  display: block;
  font-size: 12px;
  color: #6b7280;
  margin-bottom: 4px;
}

.tree-stat .value {
  font-size: 20px;
  font-weight: 600;
}

.tree-actions {
  display: flex;
  gap: 12px;
}

.tree-actions .btn {
  flex: 1;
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

.close-btn:hover {
  background: #e5e7eb;
}

@media (max-width: 768px) {
  .garden-header {
    flex-direction: column;
    gap: 16px;
  }
  
  .garden-area {
    height: 400px;
  }
}
</style>
