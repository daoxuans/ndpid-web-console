import { createRouter, createWebHashHistory } from 'vue-router'
import DashboardView from '../views/DashboardView.vue'

const routes = [
  { path: '/', component: DashboardView },
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
})

export default router
