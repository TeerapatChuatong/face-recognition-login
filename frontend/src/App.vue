<!-- src/App.vue -->
<template>
  <div id="app">
    <nav class="navbar">
      <div class="nav-container">
        <router-link to="/" class="logo">Face Recognition</router-link>
        
        <div class="nav-links">
          <template v-if="!authStore.isAuthenticated">
            <router-link to="/">หน้าแรก</router-link>
            <router-link to="/quick-login" class="quick-link">⚡ Quick Login</router-link>
            <router-link to="/register">ลงทะเบียน</router-link>
            <router-link to="/login">เข้าสู่ระบบ</router-link>
          </template>
          
          <template v-else>
            <router-link to="/dashboard">Dashboard</router-link>
            <button @click="handleLogout" class="logout-btn">ออกจากระบบ</button>
          </template>
        </div>
      </div>
    </nav>

    <main>
      <RouterView />
    </main>

    <footer class="footer">
      <p>Face Recognition Login System - Demo Version</p>
    </footer>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { RouterView } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const handleLogout = () => {
  if (confirm('ออกจากระบบ?')) {
    authStore.logout()
    router.push('/')
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: #f5f5f5;
  color: #333;
  line-height: 1.6;
}

#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

main {
  flex: 1;
}

.navbar {
  background: white;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 15px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo {
  font-size: 1.3rem;
  font-weight: 700;
  text-decoration: none;
  color: #2196F3;
}

.nav-links {
  display: flex;
  gap: 15px;
  align-items: center;
}

.nav-links a {
  text-decoration: none;
  color: #666;
  padding: 8px 16px;
  border-radius: 4px;
  font-size: 15px;
}

.nav-links a:hover {
  background: #f5f5f5;
}

.nav-links a.router-link-active {
  color: #2196F3;
  font-weight: 600;
}

/* Quick Login Link - พิเศษ */
.quick-link {
  background: linear-gradient(135deg, #FF9800, #F57C00);
  color: white !important;
  font-weight: 600;
}

.quick-link:hover {
  background: linear-gradient(135deg, #F57C00, #E65100);
}

.logout-btn {
  background: #f44336;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 15px;
  font-weight: 600;
}

.footer {
  background: #333;
  color: white;
  text-align: center;
  padding: 20px;
  margin-top: 40px;
}

.footer p {
  font-size: 0.9rem;
}

@media (max-width: 768px) {
  .nav-links {
    gap: 8px;
  }
  
  .nav-links a, .logout-btn {
    padding: 6px 12px;
    font-size: 14px;
  }
}
</style>