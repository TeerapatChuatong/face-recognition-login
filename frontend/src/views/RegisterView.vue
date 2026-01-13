<!-- src/views/RegisterView.vue -->
<template>
  <div class="register-page">
    <div class="container">
      <h1>ลงทะเบียนใบหน้า</h1>

      <!-- Success State -->
      <div v-if="registered" class="success-box">
        <div class="icon">✓</div>
        <h2>ลงทะเบียนสำเร็จ!</h2>
        <p>User ID: <strong>{{ userId }}</strong></p>
        <div class="actions">
          <router-link to="/login" class="btn success">เข้าสู่ระบบ</router-link>
          <button @click="resetForm" class="btn secondary">ลงทะเบียนใหม่</button>
        </div>
      </div>

      <!-- Register Form -->
      <div v-else class="form-box">
        <div class="input-group">
          <label>รหัสผู้ใช้ (User ID)</label>
          <input 
            v-model="userId" 
            type="text" 
            placeholder="เช่น student001"
            class="input"
          />
        </div>

        <WebcamCapture
          v-if="userId.trim()"
          ref="webcam"
          :auto-detect="true"
          @image-captured="handleRegister"
        />
        
        <p v-else class="hint">กรอก User ID เพื่อเริ่มต้น</p>

        <p v-if="error" class="error">{{ error }}</p>
        <p v-if="loading" class="info">กำลังลงทะเบียน...</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import WebcamCapture from '@/components/WebcamCapture.vue'
import { registerFace } from '@/services/api'

const webcam = ref(null)
const userId = ref('')
const loading = ref(false)
const error = ref('')
const registered = ref(false)

const handleRegister = async (imageBlob) => {
  if (!userId.value.trim()) {
    error.value = 'กรุณากรอกรหัสผู้ใช้'
    return
  }

  loading.value = true
  error.value = ''

  try {
    const result = await registerFace(userId.value, imageBlob)
    
    if (result.success) {
      registered.value = true
      if (webcam.value) webcam.value.stopCamera()
    } else {
      error.value = result.message || 'เกิดข้อผิดพลาด'
    }
  } catch (err) {
    error.value = err.response?.data?.detail || 'เกิดข้อผิดพลาด'
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  userId.value = ''
  registered.value = false
  error.value = ''
}
</script>

<style scoped>
.register-page {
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

.form-box, .success-box {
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

.input {
  width: 100%;
  padding: 12px;
  border: 2px solid #ddd;
  border-radius: 4px;
  font-size: 16px;
}

.input:focus {
  outline: none;
  border-color: #2196F3;
}

.hint {
  text-align: center;
  color: #999;
  padding: 40px;
  background: #f9f9f9;
  border-radius: 4px;
  margin: 20px 0;
}

.success-box {
  text-align: center;
}

.success-box .icon {
  width: 80px;
  height: 80px;
  background: #4CAF50;
  color: white;
  font-size: 3rem;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 20px;
}

.success-box h2 {
  color: #4CAF50;
  margin-bottom: 10px;
}

.success-box p {
  color: #666;
  margin-bottom: 30px;
}

.actions {
  display: flex;
  gap: 10px;
  justify-content: center;
}

.btn {
  padding: 12px 24px;
  border: none;
  border-radius: 4px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  text-decoration: none;
  display: inline-block;
}

.btn.success {
  background: #4CAF50;
  color: white;
}

.btn.secondary {
  background: #9E9E9E;
  color: white;
}

.error, .info {
  text-align: center;
  padding: 12px;
  border-radius: 4px;
  margin-top: 15px;
}

.error {
  background: #ffebee;
  color: #c62828;
}

.info {
  background: #e3f2fd;
  color: #1976d2;
}

@media (max-width: 768px) {
  .actions {
    flex-direction: column;
  }
  
  .btn {
    width: 100%;
  }
}
</style>