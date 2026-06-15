<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '@/api'
import { useAppStore } from '@/stores/app'
import Pagination from '@/components/Pagination.vue'

const props = defineProps({
  id: { type: [String, Number], required: true },
})

const router = useRouter()
const store = useAppStore()

const movie = ref(null)
const loading = ref(true)
const error = ref('')
const ticketQty = ref(1)
const message = ref('')
const ticketPrice = 350

const reviews = ref([])
const reviewsLoading = ref(false)
const reviewsError = ref('')
const reviewsPage = ref(1)
const reviewsTotal = ref(0)
const reviewsLimit = 5

const reviewRating = ref(5)
const reviewDesc = ref('')
const reviewSubmitting = ref(false)

async function loadMovie() {
  loading.value = true
  error.value = ''
  try {
    movie.value = await api.getMovie(props.id)
  } catch (e) {
    error.value = e.message || 'Ошибка загрузки фильма'
  } finally {
    loading.value = false
  }
}

async function loadReviews() {
  reviewsLoading.value = true
  reviewsError.value = ''
  try {
    const data = await api.getMovieReviews(props.id, {
      page: reviewsPage.value,
      limit: reviewsLimit,
    })
    reviews.value = data.items || []
    reviewsTotal.value = data.total || 0
    reviewsPage.value = data.page || 1
  } catch (e) {
    reviewsError.value = e.message || 'Ошибка загрузки отзывов'
    reviews.value = []
    reviewsTotal.value = 0
  } finally {
    reviewsLoading.value = false
  }
}

async function loadAll() {
  await Promise.all([loadMovie(), loadReviews()])
}

function addTicketToCart() {
  if (!movie.value) return
  store.addToCart({
    type: 'ticket',
    id: movie.value.id,
    name: `Билет на фильм: ${movie.value.title}`,
    price: ticketPrice,
    quantity: ticketQty.value,
    image_url: null,
  })
  message.value = `${ticketQty.value} билет(ов) на «${movie.value.title}» добавлены в корзину`
}

function openTrailer() {
  if (!movie.value?.trailer_url) {
    message.value = 'Трейлер не доступен'
    return
  }
  router.push({
    name: 'trailer',
    query: {
      url: movie.value.trailer_url,
      title: movie.value.title,
      poster: movie.value.poster_url || '',
      movieId: movie.value.id,
    },
  })
}

async function addToFavorites() {
  if (!store.isAuthenticated) {
    message.value = 'Необходимо войти'
    return
  }
  try {
    await api.addToFavorites(movie.value.id)
    message.value = 'Фильм добавлен в избранное'
  } catch (e) {
    message.value = e.message || 'Не удалось добавить'
  }
}

async function submitReview() {
  if (!store.isAuthenticated) {
    message.value = 'Необходимо войти, чтобы оставить отзыв'
    return
  }
  if (!reviewDesc.value.trim()) {
    message.value = 'Введите текст отзыва'
    return
  }

  reviewSubmitting.value = true
  message.value = ''
  try {
    await api.createReview(props.id, {
      rating: reviewRating.value,
      desc: reviewDesc.value.trim(),
    })
    message.value = 'Отзыв сохранён'
    reviewDesc.value = ''
    reviewsPage.value = 1
    await Promise.all([loadMovie(), loadReviews()])
  } catch (e) {
    message.value = e.message || 'Не удалось сохранить отзыв'
  } finally {
    reviewSubmitting.value = false
  }
}

function onReviewsPageChange(newPage) {
  reviewsPage.value = newPage
  loadReviews()
}

function formatRating(value) {
  const num = Number(value)
  return Number.isFinite(num) ? num.toFixed(1) : '0.0'
}

function formatDate(value) {
  if (!value) return ''
  return new Date(value).toLocaleDateString('ru-RU', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}

function stars(rating) {
  return '★'.repeat(rating) + '☆'.repeat(5 - rating)
}

onMounted(loadAll)
watch(() => props.id, () => {
  reviewsPage.value = 1
  loadAll()
})
</script>

<template>
  <div class="page">
    <button class="secondary" @click="router.push('/')">← В каталог</button>

    <div v-if="loading" class="empty-state">Загрузка...</div>
    <div v-else-if="error" class="alert alert-error">{{ error }}</div>

    <template v-else-if="movie">
      <h2 class="page-title">{{ movie.title }}</h2>

      <div v-if="message" class="alert alert-info">{{ message }}</div>

      <img
        v-if="movie.poster_url"
        :src="movie.poster_url"
        :alt="movie.title"
        class="movie-poster large"
      />
      <div v-else class="movie-poster large empty-state">Нет постера</div>

      <p style="margin: 16px 0">{{ movie.description || 'Описание отсутствует' }}</p>
      <p>
        ⭐️ Рейтинг: {{ formatRating(movie.rating) }}
        <span class="review-count">· {{ reviewsTotal }} отзывов</span>
      </p>

      <div class="qty-row" style="margin: 20px 0">
        <label>Количество билетов:</label>
        <input v-model.number="ticketQty" type="number" min="1" max="10" />
        <button @click="addTicketToCart">В корзину</button>
      </div>

      <div class="nav-bar">
        <button @click="openTrailer">Смотреть трейлер</button>
        <button class="secondary" @click="addToFavorites">В избранное</button>
      </div>

      <section class="reviews-section">
        <h3 class="section-title">Отзывы</h3>

        <div v-if="store.isAuthenticated" class="card review-form">
          <h4>Оставить отзыв</h4>
          <div class="qty-row">
            <label>Оценка:</label>
            <select v-model.number="reviewRating">
              <option v-for="n in 5" :key="n" :value="n">{{ n }} / 5</option>
            </select>
          </div>
          <textarea
            v-model="reviewDesc"
            class="review-textarea"
            placeholder="Ваш комментарий..."
            rows="3"
          />
          <button :disabled="reviewSubmitting" @click="submitReview">
            {{ reviewSubmitting ? 'Сохранение...' : 'Отправить отзыв' }}
          </button>
        </div>
        <p v-else class="empty-state">Войдите, чтобы оставить отзыв</p>

        <div v-if="reviewsLoading" class="empty-state">Загрузка отзывов...</div>
        <div v-else-if="reviewsError" class="alert alert-error">{{ reviewsError }}</div>
        <div v-else-if="reviews.length === 0" class="empty-state">Отзывов пока нет</div>

        <ul v-else class="reviews-list">
          <li v-for="review in reviews" :key="review.id" class="card review-item">
            <div class="review-header">
              <strong>{{ review.user?.email || 'Пользователь' }}</strong>
              <span class="review-stars">{{ stars(review.rating) }}</span>
            </div>
            <p class="review-date">{{ formatDate(review.created_at) }}</p>
            <p class="review-text">{{ review.desc }}</p>
          </li>
        </ul>

        <Pagination
          :page="reviewsPage"
          :total="reviewsTotal"
          :limit="reviewsLimit"
          @update:page="onReviewsPageChange"
        />
      </section>
    </template>
  </div>
</template>

<style scoped>
.review-count {
  color: #808080;
  font-size: 14px;
}

.reviews-section {
  margin-top: 40px;
  padding-top: 24px;
  border-top: 1px solid #2a2a2a;
}

.section-title {
  font-size: 20px;
  color: #ffffff;
  margin-bottom: 16px;
}

.review-form {
  margin-bottom: 24px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.review-form h4 {
  color: #ffffff;
}

.review-textarea {
  background-color: #2a2a2a;
  border: 1px solid #3d3d3d;
  border-radius: 4px;
  padding: 10px 12px;
  color: #ffffff;
  font-size: 16px;
  font-family: inherit;
  resize: vertical;
  width: 100%;
}

.review-textarea:focus {
  outline: none;
  border-color: #e50914;
}

.reviews-list {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.review-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.review-stars {
  color: #e50914;
  letter-spacing: 2px;
}

.review-date {
  color: #808080;
  font-size: 13px;
}

.review-text {
  color: #e0e0e0;
  white-space: pre-wrap;
}

select {
  width: auto;
  min-width: 100px;
}
</style>
