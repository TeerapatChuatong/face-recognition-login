<!-- src/views/DashboardView.vue -->
<template>
  <div class="dashboard-page">
    <div class="container">
      <!-- Header (ลบปุ่มออกจากระบบ) -->
      <div class="header">
        <h1>Dashboard</h1>
        <p>User: <strong>{{ authStore.currentUser }}</strong></p>
      </div>

      <!-- Stats -->
      <div class="stats">
        <div class="stat-card">
          <div class="stat-icon">👤</div>
          <div class="stat-info">
            <p class="stat-label">User ID</p>
            <p class="stat-value">{{ authStore.currentUser }}</p>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon">✅</div>
          <div class="stat-info">
            <p class="stat-label">Status</p>
            <p class="stat-value">Active</p>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon">🔐</div>
          <div class="stat-info">
            <p class="stat-label">Auth Method</p>
            <p class="stat-value">Face Recognition</p>
          </div>
        </div>
      </div>

      <!-- Actions -->
      <div class="actions-box">
        <h2>การจัดการ</h2>
        <div class="action-btns">
          <button @click="showUserList" class="btn primary">
            ดูผู้ใช้ทั้งหมด
          </button>
          <button @click="goToRegister" class="btn secondary">
            ลงทะเบียนใหม่
          </button>
          <button @click="deleteAccount" class="btn warning">
            ลบบัญชีของฉัน
          </button>
        </div>
      </div>

      <!-- Modal -->
      <div v-if="showUsers" class="modal" @click="closeModal">
        <div class="modal-box" @click.stop>
          <div class="modal-header">
            <h3>รายชื่อผู้ใช้</h3>
            <button @click="closeModal" class="close">×</button>
          </div>
          <div class="modal-body">
            <div v-if="userList.length === 0" class="empty">
              ไม่พบผู้ใช้
            </div>
            <div v-else class="user-list">
              <div 
                v-for="user in userList" 
                :key="user"
                class="user-item"
                :class="{ current: user === authStore.currentUser }"
              >
                <span>{{ user }}</span>
                <span v-if="user === authStore.currentUser" class="badge">คุณ</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { getUsers, deleteUser } from '@/services/api'

const router = useRouter()
const authStore = useAuthStore()

const showUsers = ref(false)
const userList = ref([])

onMounted(() => {
  if (!authStore.isAuthenticated) {
    router.push('/login')
  }
})

const showUserList = async () => {
  try {
    const result = await getUsers()
    userList.value = result.users || []
    showUsers.value = true
  } catch (err) {
    alert('ไม่สามารถโหลดข้อมูลได้')
  }
}

const closeModal = () => {
  showUsers.value = false
}

const goToRegister = () => {
  router.push('/register')
}

const deleteAccount = async () => {
  if (!confirm(`ลบบัญชี "${authStore.currentUser}"?\n\nไม่สามารถย้อนกลับได้!`)) return
  
  try {
    await deleteUser(authStore.currentUser)
    alert('ลบบัญชีสำเร็จ')
    authStore.logout()
    router.push('/')
  } catch (err) {
    alert('ไม่สามารถลบบัญชีได้')
  }
}
</script>

<style scoped>
.dashboard-page {
  min-height: calc(100vh - 200px);
  padding: 40px 20px;
}

.container {
  max-width: 900px;
  margin: 0 auto;
}

/* Header - ปรับให้กระชับ */
.header {
  background: white;
  padding: 25px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  margin-bottom: 30px;
}

h1 {
  color: #333;
  margin-bottom: 5px;
  font-size: 1.8rem;
}

.header p {
  color: #666;
  margin: 0;
  font-size: 1rem;
}

/* Stats */
.stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  font-size: 2.5rem;
}

.stat-label {
  font-size: 0.85rem;
  color: #999;
  margin-bottom: 5px;
}

.stat-value {
  font-size: 1.1rem;
  font-weight: 700;
  color: #333;
}

/* Actions */
.actions-box {
  background: white;
  padding: 25px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.actions-box h2 {
  color: #333;
  margin-bottom: 20px;
  font-size: 1.5rem;
}

.action-btns {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.btn {
  padding: 12px 24px;
  border: none;
  border-radius: 4px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
}

.btn.primary {
  background: #2196F3;
  color: white;
}

.btn.secondary {
  background: #9E9E9E;
  color: white;
}

.btn.warning {
  background: #FF9800;
  color: white;
}

/* Modal */
.modal {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
}

.modal-box {
  background: white;
  border-radius: 8px;
  max-width: 500px;
  width: 100%;
  max-height: 80vh;
  overflow: hidden;
}

.modal-header {
  padding: 20px;
  border-bottom: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.modal-header h3 {
  color: #333;
}

.close {
  background: none;
  border: none;
  font-size: 2rem;
  cursor: pointer;
  color: #999;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
}

.close:hover {
  background: #f5f5f5;
}

.modal-body {
  padding: 20px;
  max-height: 60vh;
  overflow-y: auto;
}

.empty {
  text-align: center;
  color: #999;
  padding: 40px;
}

.user-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.user-item {
  padding: 12px 16px;
  background: #f9f9f9;
  border-radius: 4px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.user-item.current {
  background: #e8f5e9;
  border: 2px solid #4CAF50;
}

.badge {
  background: #4CAF50;
  color: white;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 0.85rem;
  font-weight: 600;
}

/* Responsive */
@media (max-width: 768px) {
  .action-btns {
    flex-direction: column;
  }
  
  .btn {
    width: 100%;
  }
}
</style>