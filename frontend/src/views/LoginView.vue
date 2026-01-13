<!-- src/views/LoginView.vue -->
<template>
  <div class="login-page">
    <div class="container">
      <h1>เข้าสู่ระบบ</h1>

      <div class="form-box">
        <!-- User Selection -->
        <div class="input-group">
          <label>เลือกผู้ใช้</label>
          <div v-if="users.length > 0" class="user-select">
            <button 
              v-for="user in users" 
              :key="user"
              @click="userId = user"
              class="user-btn"
              :class="{ active: userId === user }"
            >
              {{ user }}
            </button>
          </div>
          <input 
            v-model="userId" 
            type="text" 
            placeholder="หรือพิมพ์ User ID"
            class="input"
          />
        </div>

        <!-- Webcam -->
        <WebcamCapture
          v-if="userId.trim()"
          ref="webcam"
          :auto-detect="true"
          @image-captured="handleLogin"
        />
        
        <p v-else class="hint">เลือกหรือกรอก User ID เพื่อเริ่มต้น</p>

        <!-- Confidence Score -->
        <div v-if="lastConfidence !== null" class="confidence">
          <div class="confidence-bar">
            <div 
              class="confidence-fill" 
              :style="{ width: lastConfidence + '%' }"
              :class="getConfidenceClass(lastConfidence)"
            ></div>
          </div>
          <p class="confidence-text">ความมั่นใจ: {{ lastConfidence }}%</p>
        </div>

        <!-- Messages -->
        <p v-if="error" class="error">{{ error }}</p>
        <p v-if="success" class="success">{{ success }}</p>
        <p v-if="loading" class="info">กำลังตรวจสอบ...</p>

        <div class="footer-link">
          <router-link to="/register">ยังไม่มีบัญชี? ลงทะเบียนที่นี่</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import WebcamCapture from '@/components/WebcamCapture.vue'
import { verifyFace, getUsers } from '@/services/api'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()
const webcam = ref(null)

const userId = ref('')
const loading = ref(false)
const error = ref('')
const success = ref('')
const users = ref([])
const lastConfidence = ref(null)

onMounted(async () => {
  try {
    const result = await getUsers()
    users.value = result.users || []
  } catch (err) {
    console.error('Error loading users:', err)
  }
})

const handleLogin = async (imageBlob) => {
  if (!userId.value.trim()) {
    error.value = 'กรุณาเลือก User ID'
    return
  }

  loading.value = true
  error.value = ''
  success.value = ''
  lastConfidence.value = null

  try {
    const result = await verifyFace(userId.value, imageBlob)
    lastConfidence.value = result.confidence
    
    if (result.verified) {
      success.value = 'เข้าสู่ระบบสำเร็จ!'
      authStore.login(userId.value)
      
      setTimeout(() => {
        router.push('/dashboard')
      }, 1000)
    } else {
      error.value = 'ยืนยันตัวตนไม่สำเร็จ'
    }
  } catch (err) {
    error.value = err.response?.data?.detail || 'เกิดข้อผิดพลาด'
  } finally {
    loading.value = false
  }
}

const getConfidenceClass = (confidence) => {
  if (confidence >= 80) return 'high'
  if (confidence >= 60) return 'medium'
  return 'low'
}
</script>

<style scoped>
.login-page {
  min-height: calc(100vh - 200px);
  padding: 40px 20px;
}

.container {
  max-width: 700px;
  margin: 0 auto;
}

h1 {
  text-align: center;
  color: #333;
  margin-bottom: 30px;
  font-size: 2rem;
}

.form-box {
  background: white;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.input-group {
  margin-bottom: 25px;
}

label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
  color: #333;
}

.user-select {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}

.user-btn {
  padding: 8px 16px;
  background: #f5f5f5;
  border: 2px solid #ddd;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
}

.user-btn.active {
  background: #4CAF50;
  color: white;
  border-color: #4CAF50;
}

.input {
  width: 100%;
  padding: 12px;
  border: 2px solid #ddd;
  border-radius: 4px;
  font-size: 16px;
}

.input:focus {
  outline: none;
  border-color: #4CAF50;
}

.hint {
  text-align: center;
  color: #999;
  padding: 40px;
  background: #f9f9f9;
  border-radius: 4px;
  margin: 20px 0;
}

.confidence {
  margin-top: 20px;
}

.confidence-bar {
  height: 24px;
  background: #e0e0e0;
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 8px;
}

.confidence-fill {
  height: 100%;
  transition: width 0.3s;
}

.confidence-fill.high {
  background: #4CAF50;
}

.confidence-fill.medium {
  background: #FF9800;
}

.confidence-fill.low {
  background: #f44336;
}

.confidence-text {
  text-align: center;
  font-weight: 600;
  color: #666;
}

.error, .success, .info {
  text-align: center;
  padding: 12px;
  border-radius: 4px;
  margin-top: 15px;
}

.error {
  background: #ffebee;
  color: #c62828;
}

.success {
  background: #e8f5e9;
  color: #2e7d32;
}

.info {
  background: #e3f2fd;
  color: #1976d2;
}

.footer-link {
  text-align: center;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.footer-link a {
  color: #4CAF50;
  text-decoration: none;
}

@media (max-width: 768px) {
  .user-select {
    flex-direction: column;
  }
  
  .user-btn {
    width: 100%;
  }
}
</style>