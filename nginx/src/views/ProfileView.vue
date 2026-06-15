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
      poster_url: f.movie?.poster_url || '',
      release_year: f.movie?.release_year || null,
      rating: f.movie?.rating || 0,
      genres: f.movie?.genres || [],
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

function openMovie(id) {
  router.push({ name: 'movie', params: { id } })
}

async function logout() {
  await store.logout()
  router.push('/')
}

function formatRating(value) {
  const num = Number(value)
  return Number.isFinite(num) ? num.toFixed(1) : '0.0'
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
      
      <div v-if="favorites.length" class="movies-grid">
        <div
          v-for="movie in favorites"
          :key="movie.id"
          class="movie-item"
          @click="openMovie(movie.id)"
        >
          <img
            v-if="movie.poster_url"
            :src="movie.poster_url"
            :alt="movie.title"
            class="movie-poster"
          />
          <div v-else class="movie-poster empty-state">нет фото</div>
          <div class="movie-info">
            <h3>{{ movie.title || 'Без названия' }}</h3>
            <p>Год: {{ movie.release_year || '—' }}</p>
            <p class="movie-rating">
              ⭐️ {{ formatRating(movie.rating) }}
            </p>
            <div v-if="movie.genres?.length" class="movie-genres">
              <span 
                v-for="genre in movie.genres" 
                :key="genre.id" 
                class="genre-tag"
              >
                {{ genre.name }}
              </span>
            </div>
          </div>
        </div>
      </div>
      <div v-else class="empty-state">Избранное пусто</div>

      <div class="nav-bar">
        <button class="secondary" @click="router.push('/')">В каталог</button>
        <button class="secondary" @click="logout">Выйти</button>
      </div>
    </template>
  </div>
</template>

<style scoped>
.movies-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.movie-item {
  background: #1a1a1a;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.movie-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(255, 77, 77, 0.15);
}

.movie-poster {
  width: 100%;
  aspect-ratio: 2 / 3;
  object-fit: cover;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #2a2a2a;
  color: #808080;
  font-size: 14px;
}

.movie-info {
  padding: 12px;
}

.movie-info h3 {
  margin: 0 0 4px;
  font-size: 16px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.movie-info p {
  margin: 2px 0;
  font-size: 14px;
  color: #aaa;
}

.movie-rating {
  display: flex;
  align-items: center;
  gap: 4px;
}

.movie-genres {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-top: 6px;
}

.genre-tag {
  padding: 2px 8px;
  background: #333;
  border-radius: 12px;
  font-size: 12px;
  color: #ccc;
}
</style>