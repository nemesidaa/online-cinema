<script setup>
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import VideoPlayer from '@/components/VideoPlayer.vue'

const router = useRouter()
const route = useRoute()

const trailerUrl = computed(() => route.query.url || '')
const movieTitle = computed(() => route.query.title || 'Трейлер')
const posterUrl = computed(() => route.query.poster || '')
const movieId = computed(() => route.query.movieId)

function goBack() {
  if (movieId.value) {
    router.push({ name: 'movie', params: { id: movieId.value } })
  } else {
    router.push('/')
  }
}
</script>

<template>
  <div class="page">
    <button class="secondary" @click="goBack">← К фильму</button>
    <h2 class="page-title">{{ movieTitle }}</h2>

    <VideoPlayer
      v-if="trailerUrl"
      :src="trailerUrl"
      :poster="posterUrl"
      :title="movieTitle"
    />
    <div v-else class="empty-state">Трейлер не доступен</div>

    <div class="format-hint card">
      <h4>Формат ссылок на трейлеры (Кинопоиск / CDN)</h4>
      <p>Поле <code>trailer_url</code> в БД должно содержать <strong>прямую ссылку на видео</strong>, не embed-страницу YouTube.</p>
      <ul>
        <li><code>MP4</code> — <code>https://kp.cdn.yandex.net/.../trailer.mp4</code></li>
        <li><code>HLS</code> — <code>https://kp.cdn.yandex.net/.../manifest.m3u8</code></li>
      </ul>
      <p>Постеры: <code>https://avatars.mds.yandex.net/get-kinopoisk-image/.../220x330</code></p>
    </div>
  </div>
</template>

<style scoped>
.format-hint {
  margin-top: 24px;
  font-size: 14px;
  color: #aaa;
}

.format-hint h4 {
  color: #e50914;
  margin-bottom: 8px;
}

.format-hint code {
  background: #2a2a2a;
  padding: 2px 6px;
  border-radius: 3px;
  color: #ff6b6b;
}

.format-hint ul {
  margin: 8px 0 8px 20px;
}
</style>
