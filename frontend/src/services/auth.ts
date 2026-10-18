import { computed, ref } from 'vue'
import { api, USE_API } from './api'

// Mode API   : login ke POST /api/admin/login, token JWT disimpan di sessionStorage (hilang saat tab ditutup).
// Mode statis: login PALSU untuk tes tampilan tanpa backend (tidak aman).
const DEMO = { email: 'admin@eyeframe.id', password: 'admin123' }
const TOKEN_KEY = 'pea_admin_token'
const MOCK_KEY = 'pea_admin_mock'

const token = ref<string | null>(sessionStorage.getItem(TOKEN_KEY))
const mock = ref(sessionStorage.getItem(MOCK_KEY) === '1')
const loggedIn = computed(() => (USE_API ? !!token.value : mock.value))

export function useAuth() {
  async function login(email: string, password: string) {
    if (USE_API) {
      const res = await api<{ access_token: string }>('/api/admin/login', { method: 'POST', body: JSON.stringify({ email, password }) })
      token.value = res.access_token
      sessionStorage.setItem(TOKEN_KEY, res.access_token)
      return
    }
    await new Promise((r) => setTimeout(r, 400))
    if (email === DEMO.email && password === DEMO.password) {
      sessionStorage.setItem(MOCK_KEY, '1')
      mock.value = true
      return
    }
    throw new Error('Email atau kata sandi salah')
  }
  function logout() {
    sessionStorage.removeItem(TOKEN_KEY)
    sessionStorage.removeItem(MOCK_KEY)
    token.value = null
    mock.value = false
  }
  return { loggedIn, token, login, logout, demo: DEMO }
}