// src/stores/auth.js - จัดการสถานะการ Login

import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAuthStore = defineStore('auth', () => {
  // State
  const isAuthenticated = ref(false)
  const currentUser = ref(null)
  
  // Actions
  const login = (userId) => {
    isAuthenticated.value = true
    currentUser.value = userId
    
    // บันทึกลง localStorage
    localStorage.setItem('isAuthenticated', 'true')
    localStorage.setItem('currentUser', userId)
  }
  
  const logout = () => {
    isAuthenticated.value = false
    currentUser.value = null
    
    // ลบจาก localStorage
    localStorage.removeItem('isAuthenticated')
    localStorage.removeItem('currentUser')
  }
  
  const checkAuth = () => {
    // ตรวจสอบว่ามี session หรือไม่
    const auth = localStorage.getItem('isAuthenticated')
    const user = localStorage.getItem('currentUser')
    
    if (auth === 'true' && user) {
      isAuthenticated.value = true
      currentUser.value = user
      return true
    }
    
    return false
  }
  
  // Initialize
  checkAuth()
  
  return {
    isAuthenticated,
    currentUser,
    login,
    logout,
    checkAuth
  }
})