<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import QRCode from 'qrcode'
import { useAppStore } from '@/stores/app'

const router = useRouter()
const store = useAppStore()

const qrDataUrl = ref('')
const status = ref('Ожидание оплаты...')
const paid = ref(false)

async function generateQr() {
  const total = store.cartTotal
  const orderData = {
    user_id: store.user?.id ?? null,
    total,
    items: store.cart,
    timestamp: new Date().toISOString(),
  }

  qrDataUrl.value = await QRCode.toDataURL(JSON.stringify(orderData), {
    width: 300,
    margin: 2,
  })

  status.value = 'Оплатите по QR-коду (симуляция). Нажмите «Подтвердить оплату»'
}

function confirmPayment() {
  paid.value = true
  status.value = 'Оплата прошла успешно!'
  store.clearCart()
  setTimeout(() => router.push('/'), 1500)
}

onMounted(generateQr)
</script>

<template>
  <div class="page">
    <h2 class="page-title">Оплата заказа</h2>

    <p>Ваш заказ:</p>
    <ul class="cart-list" style="margin: 16px 0">
      <li v-for="(item, idx) in store.cart" :key="idx">
        {{ item.name }} x{{ item.quantity }} = {{ item.price * item.quantity }} руб.
      </li>
    </ul>

    <div class="qr-container">
      <img v-if="qrDataUrl" :src="qrDataUrl" alt="QR-код для оплаты" />
      <p>{{ status }}</p>
    </div>

    <div class="nav-bar">
      <button v-if="!paid" @click="confirmPayment">Подтвердить оплату (симуляция)</button>
      <button class="secondary" @click="router.push('/cart')">← В корзину</button>
    </div>
  </div>
</template>
