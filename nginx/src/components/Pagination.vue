<script setup>
import { computed } from 'vue'

const props = defineProps({
  page: { type: Number, required: true },
  total: { type: Number, required: true },
  limit: { type: Number, default: 10 },
})

const emit = defineEmits(['update:page'])

const totalPages = computed(() => Math.max(1, Math.ceil(props.total / props.limit)))

const pages = computed(() => {
  const current = props.page
  const last = totalPages.value
  const delta = 2
  const range = []

  for (let i = Math.max(1, current - delta); i <= Math.min(last, current + delta); i++) {
    range.push(i)
  }
  return range
})

function goTo(page) {
  if (page >= 1 && page <= totalPages.value && page !== props.page) {
    emit('update:page', page)
  }
}
</script>

<template>
  <nav v-if="totalPages > 1" class="pagination">
    <button
      class="secondary"
      :disabled="page <= 1"
      @click="goTo(page - 1)"
    >
      ← Назад
    </button>

    <button
      v-for="p in pages"
      :key="p"
      class="page-btn"
      :class="{ active: p === page }"
      @click="goTo(p)"
    >
      {{ p }}
    </button>

    <button
      class="secondary"
      :disabled="page >= totalPages"
      @click="goTo(page + 1)"
    >
      Вперёд →
    </button>

    <span class="pagination-info">
      Страница {{ page }} из {{ totalPages }} (всего {{ total }})
    </span>
  </nav>
</template>

<style scoped>
.pagination {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-top: 24px;
}

.page-btn {
  min-width: 40px;
  padding: 8px 12px;
  background: #2a2a2a;
  font-size: 14px;
}

.page-btn.active {
  background: #e50914;
}

.page-btn:disabled,
button:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.pagination-info {
  color: #808080;
  font-size: 14px;
  margin-left: 8px;
}
</style>
