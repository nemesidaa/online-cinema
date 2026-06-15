<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '@/api'
import Pagination from '@/components/Pagination.vue'

const router = useRouter()
const search = ref('')
const genre = ref('')
const year = ref('')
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
      genre: genre.value,
      year: year.value,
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

function onFilterChange() {
  page.value = 1
  loadMovies()
}

function clearFilters() {
  search.value = ''
  genre.value = ''
  year.value = ''
  page.value = 1
  loadMovies()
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

    <div class="filters">
      <input
        v-model="search"
        class="search-field"
        placeholder="Поиск фильмов..."
        @input="onSearchInput"
      />
      
      <div class="filter-row">
        <input
          v-model="genre"
          class="filter-field"
          placeholder="Жанр (например: Боевик, Комедия)"
          @change="onFilterChange"
        />
        
        <input
          v-model="year"
          class="filter-field"
          placeholder="Год выпуска"
          type="number"
          @input="onFilterChange"
        />
      </div>
      
      <button 
        v-if="search || genre || year" 
        class="btn-clear" 
        @click="clearFilters"
      >
        ✕ Сбросить фильтры
      </button>
    </div>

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

    <Pagination
      :page="page"
      :total="total"
      :limit="limit"
      @update:page="onPageChange"
    />
  </div>
</template>

<style scoped>
.filters {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 20px;
}

.filter-row {
  display: flex;
  gap: 12px;
}

.filter-field {
  flex: 1;
  padding: 10px 14px;
  border: 1px solid #444;
  border-radius: 8px;
  background: #1a1a1a;
  color: #fff;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.filter-field:focus {
  border-color: #ff4d4d;
}

.btn-clear {
  padding: 8px 16px;
  background: transparent;
  border: 1px solid #ff4d4d;
  color: #ff4d4d;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s;
  align-self: flex-start;
}

.btn-clear:hover {
  background: #ff4d4d;
  color: #fff;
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