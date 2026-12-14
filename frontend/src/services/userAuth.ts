import { computed, ref } from 'vue'
import { ApiError, api, USE_API } from '@/services/api'

export interface UserAccount {
  id: number
  name: string
  email: string
  picture: string | null
  plan: 'free' | 'pro'
  premium_until: string | null
}

interface GoogleLoginResponse {
  access_token: string
  user: UserAccount
}

const TOKEN_KEY = 'pea_user_token'
const token = ref<string | null>(sessionStorage.getItem(TOKEN_KEY))
const user = ref<UserAccount | null>(null)
const loading = ref(false)
const ready = ref(!token.value)
const error = ref('')
const isPro = computed(() => user.value?.plan === 'pro')
let restorePromise: Promise<boolean> | null = null

export function useUserAuth() {
  async function restore(): Promise<boolean> {
    if (!token.value) {
      ready.value = true
      return true
    }
    if (restorePromise) return restorePromise

    loading.value = true
    error.value = ''
    restorePromise = (async () => {
      try {
        user.value = await api<UserAccount>('/api/auth/me', {
          headers: { Authorization: `Bearer ${token.value}` },
        })
        return true
      } catch (e) {
        if (e instanceof ApiError && e.status === 401) logout()
        else error.value = e instanceof Error ? e.message : 'Sesi akun tidak dapat diperiksa.'
        return false
      } finally {
        loading.value = false
        ready.value = true
        restorePromise = null
      }
    })()
    return restorePromise
  }

  async function loginWithGoogle(credential: string): Promise<void> {
    if (!USE_API) throw new Error('Login Google memerlukan koneksi ke backend.')
    loading.value = true
    error.value = ''
    try {
      const response = await api<GoogleLoginResponse>('/api/auth/google', {
        method: 'POST',
        body: JSON.stringify({ credential }),
      })
      sessionStorage.setItem(TOKEN_KEY, response.access_token)
      token.value = response.access_token
      user.value = response.user
      ready.value = true
    } finally {
      loading.value = false
    }
  }

  function logout() {
    sessionStorage.removeItem(TOKEN_KEY)
    token.value = null
    user.value = null
    error.value = ''
    ready.value = true
  }

  return { token, user, loading, ready, error, isPro, restore, loginWithGoogle, logout }
}
