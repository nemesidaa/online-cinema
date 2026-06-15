import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '@/api'

const TRAY_INTERVAL_MS = 90_000

export const useAppStore = defineStore('app', () => {
  const user = ref(null)
  const sessionSecure = ref(false)
  const cart = ref(JSON.parse(localStorage.getItem('cart') || '[]'))
  let trayTimer = null

  const isAuthenticated = computed(() => !!user.value && sessionSecure.value)

  function setAuth(newUser) {
    user.value = newUser
    sessionSecure.value = true
  }

  function clearAuth() {
    user.value = null
    sessionSecure.value = false
    stopAuthTray()
  }

  async function restoreSession() {
    try {
      const profile = await api.getProfile()
      setAuth(profile)
      startAuthTray()
      return true
    } catch {
      clearAuth()
      return false
    }
  }

  function startAuthTray() {
    stopAuthTray()
    if (!sessionSecure.value) return
    trayTimer = setInterval(async () => {
      try {
        await api.refreshAccess()
      } catch {
        clearAuth()
      }
    }, TRAY_INTERVAL_MS)
  }

  function stopAuthTray() {
    if (trayTimer) {
      clearInterval(trayTimer)
      trayTimer = null
    }
  }

  async function login(email, password) {
    const data = await api.login(email, password)
    setAuth(data.user)
    startAuthTray()
    return data
  }

  async function logout() {
    try {
      await api.logout()
    } finally {
      clearAuth()
    }
  }

  function saveCart() {
    localStorage.setItem('cart', JSON.stringify(cart.value))
  }

  function addToCart(item) {
    const existing = cart.value.find(
      (i) => i.type === item.type && i.id === item.id
    )
    if (existing) {
      existing.quantity += item.quantity
    } else {
      cart.value.push({ ...item })
    }
    saveCart()
  }

  function clearCart() {
    cart.value = []
    saveCart()
  }

  const cartTotal = computed(() =>
    cart.value.reduce((sum, item) => sum + item.price * item.quantity, 0)
  )

  return {
    user,
    sessionSecure,
    cart,
    isAuthenticated,
    cartTotal,
    setAuth,
    clearAuth,
    restoreSession,
    startAuthTray,
    stopAuthTray,
    login,
    logout,
    addToCart,
    clearCart,
    saveCart,
  }
})
