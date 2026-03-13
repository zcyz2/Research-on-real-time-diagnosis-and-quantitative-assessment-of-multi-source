import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: () => import('./views/Dashboard.vue')
  },
  {
    path: '/history',
    name: 'History',
    component: () => import('./views/History.vue')
  }
]

export default createRouter({
  history: createWebHistory(),
  routes
})
