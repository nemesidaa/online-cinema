<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '@/api'
import { useAppStore } from '@/stores/app'

const router = useRouter()
const store = useAppStore()
const products = ref([])
const loading = ref(true)
const error = ref('')
const message = ref('')
const activeCategory = ref('')
const quantities = ref({})

const categories = computed(() => {
  const cats = [...new Set(products.value.map((p) => p.category))]
  if (cats.length && !activeCategory.value) {
    activeCategory.value = cats[0]
  }
  return cats
})

const filteredProducts = computed(() =>
  products.value.filter((p) => p.category === activeCategory.value)
)

async function loadProducts() {
  loading.value = true
  error.value = ''
  try {
    products.value = await api.getProducts()
    products.value.forEach((p) => {
      quantities.value[p.id] = 1
    })
  } catch (e) {
    error.value = e.message || 'Ошибка загрузки закусок'
    products.value = []
  } finally {
    loading.value = false
  }
}

function addToCart(product) {
  const qty = quantities.value[product.id] || 1
  store.addToCart({
    type: 'product',
    id: product.id,
    name: product.name,
    price: product.price,
    quantity: qty,
    image_url: product.image_url,
  })
  message.value = `${product.name} добавлен в корзину`
}

onMounted(loadProducts)
</script>

<template>
  <div class="page">
    <h2 class="page-title">Закуски</h2>
    <p class="page-subtitle">Доставка снеков и напитков прямо к вашему сеансу</p>

    <div v-if="message" class="alert alert-info">{{ message }}</div>
    <div v-if="loading" class="empty-state">Загрузка...</div>
    <div v-else-if="error" class="alert alert-error">{{ error }}</div>
    <div v-else-if="products.length === 0" class="empty-state">Закуски временно недоступны</div>

    <template v-else>
      <div class="tabs">
        <button
          v-for="cat in categories"
          :key="cat"
          class="tab"
          :class="{ active: activeCategory === cat }"
          @click="activeCategory = cat"
        >
          {{ cat }}
        </button>
      </div>

      <div class="product-grid">
        <div v-for="product in filteredProducts" :key="product.id" class="card product-card">
          <span v-if="product.image_url" class="product-emoji">{{ product.image_url }}</span>
          <strong>{{ product.name }}</strong>
          <span class="product-price">{{ product.price }} руб.</span>
          <div class="qty-row">
            <label>Кол-во:</label>
            <input
              v-model.number="quantities[product.id]"
              type="number"
              min="1"
              max="10"
            />
          </div>
          <button @click="addToCart(product)">В корзину</button>
        </div>
      </div>
    </template>

    <div class="nav-bar">
      <button class="secondary" @click="router.push('/')">В каталог</button>
    </div>
  </div>
</template>

<style scoped>
.page-subtitle {
  color: #888;
  margin: -12px 0 20px;
  font-size: 15px;
}

.product-emoji {
  font-size: 42px;
  text-align: center;
  display: block;
}

.product-price {
  color: #e50914;
  font-weight: 700;
}
</style>
