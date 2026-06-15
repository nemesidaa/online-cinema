<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '@/api'
import { useAppStore } from '@/stores/app'
import AuthDialog from '@/components/AuthDialog.vue'

const router = useRouter()
const store = useAppStore()

const profile = ref(null)
const favorites = ref([])
const loading = ref(true)
const error = ref('')
const showAuth = ref(false)

async function loadProfile() {
  if (!store.isAuthenticated) {
    showAuth.value = true
    loading.value = false
    return
  }

  loading.value = true
  error.value = ''
  try {
    profile.value = await api.getProfile()
    const favs = await api.getFavorites()
    favorites.value = favs.map((f) => ({
      id: f.movie?.id || f.movie_id,
      title: f.movie?.title || 'Без названия',
    }))
  } catch (e) {
    error.value = e.message || 'Не удалось загрузить профиль'
  } finally {
    loading.value = false
  }
}

function onAuthSuccess() {
  showAuth.value = false
  loadProfile()
}

async function logout() {
  await store.logout()
  router.push('/')
}

onMounted(loadProfile)
</script>

<template>
  <div class="page">
    <h2 class="page-title">Мой профиль</h2>

    <AuthDialog v-if="showAuth" @success="onAuthSuccess" @close="router.push('/')" />

    <div v-if="loading" class="empty-state">Загрузка...</div>
    <div v-else-if="error" class="alert alert-error">{{ error }}</div>

    <template v-else-if="profile">
      <div class="card" style="margin-bottom: 20px">
        <p><strong>Email:</strong> {{ profile.email }}</p>
        <p><strong>Роль:</strong> {{ profile.role || 'user' }}</p>
      </div>

      <h3 style="margin-bottom: 12px">Избранное:</h3>
      <ul v-if="favorites.length" class="cart-list">
        <li v-for="fav in favorites" :key="fav.id">
          <router-link :to="{ name: 'movie', params: { id: fav.id } }">
            {{ fav.title }}
          </router-link>
        </li>
      </ul>
      <div v-else class="empty-state">Избранное пусто</div>

      <div class="nav-bar">
        <button class="secondary" @click="router.push('/')">В каталог</button>
        <button class="secondary" @click="logout">Выйти</button>
      </div>
    </template>
  </div>
</template>
