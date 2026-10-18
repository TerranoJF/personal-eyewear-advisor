import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { useAuth } from './services/auth'
import './assets/main.css'
 
// Token admin ditolak server (kedaluwarsa) -> keluar dan kembali ke halaman login.
window.addEventListener('pea:unauthorized', () => {
  useAuth().logout()
  router.push({ name: 'admin-login' })
})
 
createApp(App).use(router).mount('#app')
 