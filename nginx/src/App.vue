<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAppStore } from '@/stores/app'
import AuthDialog from '@/components/AuthDialog.vue'
import bgImage from '@/assets/image.png'

const router = useRouter()
const store = useAppStore()
const showAuth = ref(false)

const headerVisible = ref(true)
const footerVisible = ref(true)
const bgX = ref(0)
const bgY = ref(0)

const navLinks = [
  { label: 'Каталог', path: '/' },
  { label: 'Закуски', path: '/products' },
  { label: 'Корзина', path: '/cart' },
  { label: 'Профиль', path: '/profile' },
  { label: 'О нас', path: '/about' },
]

const socialLinks = [
  { label: 'Telegram', href: '#' },
  { label: 'VK', href: '#' },
  { label: 'YouTube', href: '#' },
]

function onMouseMove(e) {
  const { clientX, clientY } = e
  const { innerWidth, innerHeight } = window
  const nx = (clientX / innerWidth - 0.5) * 2
  const ny = (clientY / innerHeight - 0.5) * 2
  bgX.value = -nx * 18
  bgY.value = -ny * 18
  headerVisible.value = clientY < 80
  footerVisible.value = clientY > innerHeight - 80
}

onMounted(async () => {
  window.addEventListener('mousemove', onMouseMove)
  const ok = await store.restoreSession()
  if (!ok) showAuth.value = true
})

onUnmounted(() => {
  window.removeEventListener('mousemove', onMouseMove)
  store.stopAuthTray()
})

function onAuthSuccess() {
  showAuth.value = false
}

function onAuthClose() {
  showAuth.value = false
}
</script>

<template>
  <div id="app-root">
    <div
      class="parallax-bg"
      :style="{
        backgroundImage: `url(${bgImage})`,
        transform: `translate(${bgX}px, ${bgY}px) scale(1.08)`,
      }"
    />
    <div class="bg-overlay" />

    <header class="app-header" :class="{ visible: headerVisible }">
      <h1 class="logo" @click="router.push('/')">
        <span class="logo-accent">КРУТОЙ</span> КИНОТЕАТР
      </h1>
      <nav class="header-nav">
        <button
          v-for="link in navLinks"
          :key="link.path"
          class="nav-link"
          @click="router.push(link.path)"
        >
          {{ link.label }}
        </button>
      </nav>
    </header>

    <main class="app-main">
      <RouterView />
    </main>

    <footer class="app-footer" :class="{ visible: footerVisible }">
      <div class="footer-grid">
        <div class="footer-col">
          <h4>Навигация</h4>
          <ul>
            <li v-for="link in navLinks" :key="'f-' + link.path">
              <a href="#" @click.prevent="router.push(link.path)">{{ link.label }}</a>
            </li>
          </ul>
        </div>
        <div class="footer-col">
          <h4>Соцсети</h4>
          <ul>
            <li v-for="s in socialLinks" :key="s.label">
              <a :href="s.href">{{ s.label }}</a>
            </li>
          </ul>
        </div>
      </div>
      <p class="footer-brand">nemesidaa</p>
    </footer>

    <AuthDialog
      v-if="showAuth && !store.isAuthenticated"
      @success="onAuthSuccess"
      @close="onAuthClose"
    />
  </div>
</template>

<style scoped>
#app-root {
  min-height: 100vh;
  position: relative;
  overflow-x: hidden;
}

.parallax-bg {
  position: fixed;
  inset: -40px;
  background-size: cover;
  background-position: center;
  filter: blur(14px) grayscale(40%) brightness(0.35);
  transition: transform 0.15s ease-out;
  z-index: 0;
  pointer-events: none;
}

.bg-overlay {
  position: fixed;
  inset: 0;
  background: linear-gradient(
    160deg,
    rgba(10, 10, 10, 0.92) 0%,
    rgba(30, 10, 12, 0.88) 50%,
    rgba(8, 8, 8, 0.94) 100%
  );
  z-index: 1;
  pointer-events: none;
}

.app-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18px 32px;
  background: rgba(12, 12, 12, 0.75);
  backdrop-filter: blur(12px);
  border-bottom: 2px solid transparent;
  border-image: linear-gradient(90deg, transparent, #e50914, transparent) 1;
  transform: translateY(-110%);
  transition: transform 0.35s cubic-bezier(0.4, 0, 0.2, 1);
}

.app-header.visible {
  transform: translateY(0);
}

.logo {
  font-size: 26px;
  font-weight: 900;
  letter-spacing: 0.15em;
  color: #e0e0e0;
  cursor: pointer;
  text-transform: uppercase;
}

.logo-accent {
  color: #e50914;
}

.header-nav {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.nav-link {
  background: transparent;
  color: #bbb;
  border: 1px solid transparent;
  padding: 8px 14px;
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  transition: all 0.2s ease;
}

.nav-link:hover {
  color: #fff;
  border-color: #e50914;
  background: rgba(229, 9, 20, 0.12);
}

.app-main {
  position: relative;
  z-index: 2;
  padding: 100px 0 120px;
  min-height: 100vh;
}

.app-footer {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 100;
  padding: 24px 32px 16px;
  background: rgba(10, 10, 10, 0.85);
  backdrop-filter: blur(12px);
  border-top: 2px solid transparent;
  border-image: linear-gradient(90deg, transparent, #8b0000, transparent) 1;
  transform: translateY(110%);
  transition: transform 0.35s cubic-bezier(0.4, 0, 0.2, 1);
}

.app-footer.visible {
  transform: translateY(0);
}

.footer-grid {
  display: flex;
  gap: 48px;
  justify-content: center;
  flex-wrap: wrap;
  margin-bottom: 16px;
}

.footer-col h4 {
  color: #e50914;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  margin-bottom: 10px;
}

.footer-col ul {
  list-style: none;
}

.footer-col a {
  color: #888;
  font-size: 14px;
  line-height: 1.8;
  transition: color 0.2s;
}

.footer-col a:hover {
  color: #e50914;
}

.footer-brand {
  text-align: center;
  color: #e50914;
  font-size: 18px;
  font-weight: 800;
  letter-spacing: 0.3em;
  text-transform: lowercase;
  padding-top: 8px;
  border-top: 1px solid #2a2a2a;
}
</style>
