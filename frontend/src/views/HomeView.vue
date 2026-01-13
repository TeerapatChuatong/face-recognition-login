<!-- src/views/HomeView.vue -->
<template>
  <div class="home">
    <div class="hero">
      <h1>Face Recognition Login</h1>
      <p>ระบบเข้าสู่ระบบด้วยใบหน้า</p>
      
      <div class="actions">
        <router-link to="/register" class="btn primary large">
          ลงทะเบียน
        </router-link>
        <router-link to="/login" class="btn success large">
          เข้าสู่ระบบ
        </router-link>
      </div>
      
      <div class="features">
        <div class="feature-item">
          <span>🔒</span>
          <p>ปลอดภัย</p>
        </div>
        <div class="feature-item">
          <span>⚡</span>
          <p>รวดเร็ว</p>
        </div>
        <div class="feature-item">
          <span>📱</span>
          <p>สะดวก</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

onMounted(() => {
  if (authStore.isAuthenticated) {
    router.push('/dashboard')
  }
})
</script>

<style scoped>
.home {
  min-height: calc(100vh - 200px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
}

.hero {
  text-align: center;
  max-width: 600px;
}

h1 {
  font-size: 2.5rem;
  color: #333;
  margin-bottom: 10px;
}

p {
  font-size: 1.2rem;
  color: #666;
  margin-bottom: 40px;
}

.actions {
  display: flex;
  gap: 15px;
  justify-content: center;
  margin-bottom: 60px;
}

.btn {
  padding: 14px 32px;
  border: none;
  border-radius: 4px;
  font-size: 16px;
  font-weight: 600;
  text-decoration: none;
  display: inline-block;
}

.btn.large {
  padding: 16px 40px;
  font-size: 18px;
}

.btn.primary {
  background: #2196F3;
  color: white;
}

.btn.success {
  background: #4CAF50;
  color: white;
}

.features {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 30px;
  margin-top: 40px;
}

.feature-item {
  padding: 20px;
  background: #f9f9f9;
  border-radius: 8px;
}

.feature-item span {
  font-size: 2.5rem;
  display: block;
  margin-bottom: 10px;
}

.feature-item p {
  font-size: 1rem;
  color: #666;
  margin: 0;
}

@media (max-width: 768px) {
  h1 {
    font-size: 2rem;
  }
  
  .actions {
    flex-direction: column;
  }
  
  .btn {
    width: 100%;
  }
  
  .features {
    grid-template-columns: 1fr;
    gap: 15px;
  }
}
</style>