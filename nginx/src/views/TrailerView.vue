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
