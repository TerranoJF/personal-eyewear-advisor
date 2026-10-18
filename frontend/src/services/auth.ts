import { ref } from 'vue'

// PERINGATAN: login ini hanya MOCK untuk pengujian tampilan. Tidak aman.
// Proteksi sesungguhnya harus di backend (POST /api/admin/login + JWT) — tahap integrasi.
const DEMO = { email: 'admin@eyeframe.id', password: 'admin123' }
const KEY = 'pea_admin_mock'
const loggedIn = ref(sessionStorage.getItem(KEY) === '1')

export function useAuth() {
  async function login(email: string, password: string) {
    await new Promise((r) => setTimeout(r, 400))
    if (email === DEMO.email && password === DEMO.password) {
      sessionStorage.setItem(KEY, '1')
      loggedIn.value = true
      return
    }
    throw new Error('Email atau kata sandi salah')
  }
  function logout() { sessionStorage.removeItem(KEY); loggedIn.value = false }
  return { loggedIn, login, logout, demo: DEMO }
}
