<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '@/api'
import Pagination from '@/components/Pagination.vue'

const router = useRouter()
const search = ref('')
const movies = ref([])
const loading = ref(false)
const error = ref('')
const page = ref(1)
const total = ref(0)
const limit = 10

async function loadMovies() {
  loading.value = true
  error.value = ''
  try {
    const data = await api.getMovies({
      search: search.value,
      page: page.value,
      limit,
    })
    movies.value = data.items || []
    total.value = data.total || 0
    page.value = data.page || 1
  } catch (e) {
    error.value = e.message || 'Ошибка загрузки каталога'
    movies.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

function openMovie(id) {
  router.push({ name: 'movie', params: { id } })
}

function onPageChange(newPage) {
  page.value = newPage
  loadMovies()
}

let debounceTimer
function onSearchInput() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    page.value = 1
    loadMovies()
  }, 300)
}

function formatRating(value) {
  const num = Number(value)
  return Number.isFinite(num) ? num.toFixed(1) : '0.0'
}

onMounted(loadMovies)
</script>

<template>
  <div class="page">
    <h2 class="page-title">Каталог фильмов</h2>

    <input
      v-model="search"
      class="search-field"
      placeholder="Поиск фильмов..."
      @input="onSearchInput"
    />

    <div v-if="loading" class="empty-state">Загрузка...</div>
    <div v-else-if="error" class="alert alert-error">{{ error }}</div>

    <div v-else-if="movies.length === 0" class="empty-state">
      Фильмы не найдены
    </div>

    <div v-else class="movies-list">
      <div
        v-for="movie in movies"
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
            <span class="review-count">
              · {{ movie.review_count || 0 }}
              {{ (movie.review_count || 0) === 1 ? 'отзыв' : 'отзывов' }}
            </span>
          </p>
        </div>
      </div>
    </div>

    <Pagination
      :page="page"
      :total="total"
      :limit="limit"
      @update:page="onPageChange"
    />
  </div>
</template>

<style scoped>
.movie-rating {
  display: flex;
  align-items: center;
  gap: 4px;
  flex-wrap: wrap;
}

.review-count {
  color: #808080;
  font-size: 14px;
}
</style>
