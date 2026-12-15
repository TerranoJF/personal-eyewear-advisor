import { createRouter, createWebHistory } from 'vue-router'
import { useAuth } from '@/services/auth'
import { useAdvisor } from '@/composables/useAdvisor'

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: () => ({ top: 0 }),
  routes: [
    { path: '/', name: 'home', component: () => import('@/views/HomeView.vue') },
    { path: '/plans', name: 'plans', component: () => import('@/views/PlansView.vue') },
    { path: '/advisor', name: 'advisor', component: () => import('@/views/AdvisorView.vue') },
    { path: '/advisor/hasil', name: 'advisor-results', component: () => import('@/views/AdvisorResultsView.vue') },
    { path: '/frames', name: 'frames', component: () => import('@/views/FramesView.vue') },
    { path: '/frames/:id', name: 'frame-detail', component: () => import('@/views/ProductDetailView.vue'), props: true },
    { path: '/admin/login', name: 'admin-login', meta: { bare: true }, component: () => import('@/views/AdminLoginView.vue') },
    {
      path: '/admin', meta: { bare: true, admin: true }, component: () => import('@/views/admin/AdminLayoutView.vue'),
      children: [
        { path: '', name: 'admin', component: () => import('@/views/admin/AdminOverviewView.vue') },
        { path: 'products', name: 'admin-products', component: () => import('@/views/admin/AdminProductsView.vue') },
        { path: 'incoming', name: 'admin-incoming', component: () => import('@/views/admin/AdminIncomingView.vue') },
      ],
    },
    { path: '/:pathMatch(.*)*', name: 'not-found', component: () => import('@/views/NotFoundView.vue') },
  ],
})

router.beforeEach((to) => {
  const { loggedIn } = useAuth()
  if (to.matched.some((r) => r.meta.admin) && !loggedIn.value) return { name: 'admin-login' }
  if (to.name === 'admin-login' && loggedIn.value) return { name: 'admin' }
  if (to.name === 'advisor-results' && !useAdvisor().results.value.length) return { name: 'advisor' }
})

export default router
