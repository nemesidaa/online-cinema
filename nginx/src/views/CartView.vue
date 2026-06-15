<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAppStore } from '@/stores/app'

const router = useRouter()
const store = useAppStore()
const message = ref('')

const total = computed(() => store.cartTotal)

function clearCart() {
  store.clearCart()
  message.value = 'Корзина очищена'
}

function checkout() {
  if (!store.cart.length) {
    message.value = 'Корзина пуста'
    return
  }
  if (!store.isAuthenticated) {
    message.value = 'Для оплаты необходимо войти'
    return
  }
  router.push('/payment')
}
</script>

<template>
  <div class="page">
    <h2 class="page-title">Корзина</h2>

    <div v-if="message" class="alert alert-info">{{ message }}</div>

    <ul v-if="store.cart.length" class="cart-list">
      <li v-for="(item, idx) in store.cart" :key="idx">
        {{ item.name }} x{{ item.quantity }} = {{ item.price * item.quantity }} руб.
      </li>
    </ul>
    <div v-else class="empty-state">Корзина пуста</div>

    <p class="total-label">Итого: {{ total }} руб.</p>

    <div class="nav-bar">
      <button class="secondary" @click="clearCart">Очистить корзину</button>
      <button @click="checkout">Перейти к оплате</button>
      <button class="secondary" @click="router.push('/')">В каталог</button>
    </div>
  </div>
</template>
