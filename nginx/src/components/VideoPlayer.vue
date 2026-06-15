<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import Hls from 'hls.js'

const props = defineProps({
  src: { type: String, required: true },
  poster: { type: String, default: '' },
  title: { type: String, default: 'Трейлер' },
})

const videoRef = ref(null)
const playing = ref(false)
const currentTime = ref(0)
const duration = ref(0)
const volume = ref(1)
const muted = ref(false)
let hls = null

const isHls = () => props.src.includes('.m3u8')

function togglePlay() {
  const video = videoRef.value
  if (!video) return
  if (video.paused) video.play()
  else video.pause()
}

function onTimeUpdate() {
  currentTime.value = videoRef.value?.currentTime || 0
}

function onLoaded() {
  duration.value = videoRef.value?.duration || 0
}

function seek(e) {
  const video = videoRef.value
  if (!video || !duration.value) return
  const rect = e.currentTarget.getBoundingClientRect()
  const ratio = (e.clientX - rect.left) / rect.width
  video.currentTime = ratio * duration.value
}

function formatTime(sec) {
  const m = Math.floor(sec / 60)
  const s = Math.floor(sec % 60)
  return `${m}:${String(s).padStart(2, '0')}`
}

function toggleMute() {
  const video = videoRef.value
  if (!video) return
  video.muted = !video.muted
  muted.value = video.muted
}

function onVolumeInput() {
  const video = videoRef.value
  if (!video) return
  video.volume = volume.value
  muted.value = volume.value === 0
}

function initPlayer() {
  const video = videoRef.value
  if (!video || !props.src) return

  if (hls) {
    hls.destroy()
    hls = null
  }

  if (isHls() && Hls.isSupported()) {
    hls = new Hls()
    hls.loadSource(props.src)
    hls.attachMedia(video)
  } else if (isHls() && video.canPlayType('application/vnd.apple.mpegurl')) {
    video.src = props.src
  } else {
    video.src = props.src
  }
}

onMounted(initPlayer)
onUnmounted(() => hls?.destroy())
watch(() => props.src, initPlayer)
</script>

<template>
  <div class="cinema-player">
    <div class="player-screen">
      <video
        ref="videoRef"
        :poster="poster"
        playsinline
        @play="playing = true"
        @pause="playing = false"
        @timeupdate="onTimeUpdate"
        @loadedmetadata="onLoaded"
        @click="togglePlay"
      />
      <button v-if="!playing" class="play-overlay" @click="togglePlay" aria-label="Play">
        <span class="play-icon">▶</span>
      </button>
    </div>

    <div class="player-controls">
      <button class="ctrl-btn" @click="togglePlay">{{ playing ? '⏸' : '▶' }}</button>
      <span class="time">{{ formatTime(currentTime) }} / {{ formatTime(duration) }}</span>
      <div class="progress-bar" @click="seek">
        <div
          class="progress-fill"
          :style="{ width: duration ? `${(currentTime / duration) * 100}%` : '0%' }"
        />
      </div>
      <button class="ctrl-btn" @click="toggleMute">{{ muted ? '🔇' : '🔊' }}</button>
      <input
        v-model.number="volume"
        type="range"
        min="0"
        max="1"
        step="0.05"
        class="volume-slider"
        @input="onVolumeInput"
      />
    </div>
    <p class="player-title">{{ title }}</p>
  </div>
</template>

<style scoped>
.cinema-player {
  background: linear-gradient(145deg, #0a0a0a, #1a1a1a);
  border: 1px solid #3d1418;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 8px 32px rgba(229, 9, 20, 0.15);
}

.player-screen {
  position: relative;
  background: #000;
  aspect-ratio: 16 / 9;
}

.player-screen video {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
}

.play-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.35);
  border: none;
  cursor: pointer;
}

.play-icon {
  width: 72px;
  height: 72px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(229, 9, 20, 0.85);
  border-radius: 50%;
  font-size: 28px;
  color: #fff;
  padding-left: 4px;
}

.player-controls {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  background: #141414;
  border-top: 1px solid #2a2a2a;
}

.ctrl-btn {
  background: transparent;
  border: 1px solid #3d3d3d;
  padding: 6px 10px;
  font-size: 14px;
  min-width: auto;
}

.ctrl-btn:hover {
  background: #2a2a2a;
  border-color: #e50914;
}

.time {
  font-size: 12px;
  color: #999;
  white-space: nowrap;
}

.progress-bar {
  flex: 1;
  height: 6px;
  background: #2a2a2a;
  border-radius: 3px;
  cursor: pointer;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #8b0000, #e50914);
  border-radius: 3px;
  transition: width 0.1s linear;
}

.volume-slider {
  width: 80px;
  accent-color: #e50914;
}

.player-title {
  padding: 8px 16px 12px;
  color: #ccc;
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}
</style>
