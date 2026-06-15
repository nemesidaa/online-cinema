<script setup>
import { ref } from 'vue'
import { api } from '@/api'
import { useAppStore } from '@/stores/app'

const emit = defineEmits(['success', 'close'])
const store = useAppStore()

const mode = ref('login')
const error = ref('')
const success = ref('')

const loginEmail = ref('')
const loginPassword = ref('')

const regEmail = ref('')
const regPassword = ref('')
const regConfirm = ref('')

async function doLogin() {
  error.value = ''
  if (!loginEmail.value.trim() || !loginPassword.value.trim()) {
    error.value = 'Заполните все поля'
    return
  }
  try {
    await store.login(loginEmail.value.trim(), loginPassword.value.trim())
    emit('success')
  } catch (e) {
    error.value = e.message || 'Неверные учётные данные'
  }
}

async function doRegister() {
  error.value = ''
  success.value = ''
  if (!regEmail.value.trim() || !regPassword.value.trim()) {
    error.value = 'Заполните email и пароль'
    return
  }
  if (regPassword.value !== regConfirm.value) {
    error.value = 'Пароли не совпадают'
    return
  }
  try {
    await api.register(regEmail.value.trim(), regPassword.value.trim())
    success.value = 'Регистрация успешна. Теперь войдите.'
    mode.value = 'login'
    loginEmail.value = regEmail.value.trim()
    loginPassword.value = ''
  } catch (e) {
    error.value = e.message || 'Не удалось зарегистрироваться'
  }
}

function skipAuth() {
  emit('close')
}
</script>

<template>
  <div class="modal-overlay" @click.self="skipAuth">
    <div class="modal">
      <h2>{{ mode === 'login' ? 'Вход' : 'Регистрация' }}</h2>

      <div v-if="error" class="alert alert-error">{{ error }}</div>
      <div v-if="success" class="alert alert-success">{{ success }}</div>

      <form v-if="mode === 'login'" @submit.prevent="doLogin">
        <input v-model="loginEmail" type="email" placeholder="Email" />
        <input v-model="loginPassword" type="password" placeholder="Пароль" />
        <button type="submit">Войти</button>
        <button type="button" class="link-btn" @click="mode = 'register'">
          Зарегистрироваться
        </button>
        <button type="button" class="link-btn" @click="skipAuth">
          Продолжить как гость
        </button>
      </form>

      <form v-else @submit.prevent="doRegister">
        <input v-model="regEmail" type="email" placeholder="Email" />
        <input v-model="regPassword" type="password" placeholder="Пароль" />
        <input v-model="regConfirm" type="password" placeholder="Повторите пароль" />
        <button type="submit">Зарегистрироваться</button>
        <button type="button" class="link-btn" @click="mode = 'login'">
          Войти
        </button>
      </form>
    </div>
  </div>
</template>
