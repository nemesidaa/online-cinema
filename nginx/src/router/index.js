import { createRouter, createWebHistory } from 'vue-router'
import CatalogView from '@/views/CatalogView.vue'
import MovieView from '@/views/MovieView.vue'
import ProfileView from '@/views/ProfileView.vue'
import TrailerView from '@/views/TrailerView.vue'
import CartView from '@/views/CartView.vue'
import ProductsView from '@/views/ProductsView.vue'
import PaymentView from '@/views/PaymentView.vue'
import AboutView from '@/views/AboutView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'catalog', component: CatalogView },
    { path: '/movie/:id', name: 'movie', component: MovieView, props: true },
    { path: '/profile', name: 'profile', component: ProfileView },
    { path: '/trailer', name: 'trailer', component: TrailerView },
    { path: '/cart', name: 'cart', component: CartView },
    { path: '/products', name: 'products', component: ProductsView },
    { path: '/payment', name: 'payment', component: PaymentView },
    { path: '/about', name: 'about', component: AboutView },
  ],
})

export default router
