<script setup>
const config = useRuntimeConfig()
const api = String(config.public.apiBase).replace(/\/+$/, '')

const CATEGORY_COLORS = {
  'oziq-ovqat': 'var(--green)',
  transport: 'var(--blue)',
  uy: 'var(--violet)',
  aloqa: 'var(--teal)',
  'koʻngilochar': 'var(--amber)',
  boshqa: 'var(--muted)',
}

const { data: catData } = await useFetch(`${api}/api/categories`)
const categories = computed(() => catData.value?.categories ?? ['boshqa'])

const { data: expenses, refresh: refreshList } = await useFetch(`${api}/api/expenses`)
const { data: stats, refresh: refreshStats } = await useFetch(`${api}/api/stats`)

const title = ref('')
const amount = ref('')
const category = ref('oziq-ovqat')
const saving = ref(false)
const error = ref('')

const maxCategoryTotal = computed(() => {
  const list = stats.value?.byCategory ?? []
  return list.length ? Math.max(...list.map((c) => c.total)) : 0
})

function money(sum) {
  return new Intl.NumberFormat('ru-RU').format(sum ?? 0) + ' soʻm'
}

function colorOf(cat) {
  return CATEGORY_COLORS[cat] ?? 'var(--muted)'
}

async function refreshAll() {
  await Promise.all([refreshList(), refreshStats()])
}

async function add() {
  error.value = ''
  const parsed = Number(String(amount.value).replace(/\s/g, ''))

  if (!title.value.trim()) return (error.value = 'Nomini yozing')
  if (!Number.isFinite(parsed) || parsed <= 0) return (error.value = 'Summa musbat son boʻlishi kerak')

  saving.value = true
  try {
    await $fetch(`${api}/api/expenses`, {
      method: 'POST',
      body: { title: title.value, amount: Math.round(parsed), category: category.value },
    })
    title.value = ''
    amount.value = ''
    await refreshAll()
  } catch (e) {
    error.value = e?.data?.detail ? String(e.data.detail) : 'Saqlab boʻlmadi'
  } finally {
    saving.value = false
  }
}

async function remove(id) {
  try {
    await $fetch(`${api}/api/expenses/${id}`, { method: 'DELETE' })
    await refreshAll()
  } catch {
    error.value = 'Oʻchirib boʻlmadi'
  }
}
</script>

<template>
  <main class="shell">
    <header class="top">
      <div>
        <h1>Xarajat<span>.</span></h1>
        <p class="tagline">Nuxt 3 frontend · FastAPI backend · SQLite</p>
      </div>
      <div class="total-box">
        <div class="label">Jami</div>
        <div class="value">{{ money(stats?.total) }}</div>
        <div class="sub">{{ stats?.count ?? 0 }} ta yozuv</div>
      </div>
    </header>

    <section class="panel">
      <h2>Yangi xarajat</h2>
      <form class="add" @submit.prevent="add">
        <input v-model="title" type="text" placeholder="Nima uchun?" maxlength="120" />
        <input v-model="amount" type="text" inputmode="numeric" placeholder="Summa" />
        <select v-model="category">
          <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
        </select>
        <button type="submit" :disabled="saving">{{ saving ? '…' : 'Qoʻshish' }}</button>
      </form>
      <p v-if="error" class="error">{{ error }}</p>
    </section>

    <section v-if="stats?.byCategory?.length" class="panel">
      <h2>Kategoriyalar boʻyicha</h2>
      <div class="bars">
        <div v-for="c in stats.byCategory" :key="c.category" class="bar-row">
          <span>{{ c.category }}</span>
          <span class="bar-track">
            <span
              class="bar-fill"
              :style="{
                width: maxCategoryTotal ? (c.total / maxCategoryTotal) * 100 + '%' : '0%',
                background: colorOf(c.category),
              }"
            />
          </span>
          <span class="money">{{ money(c.total) }}</span>
        </div>
      </div>
    </section>

    <section class="panel">
      <h2>Soʻnggi xarajatlar</h2>
      <p v-if="!expenses?.length" class="empty">Hali yozuv yoʻq — birinchisini qoʻshing.</p>
      <ul v-else class="items">
        <li v-for="e in expenses" :key="e.id">
          <span class="dot" :style="{ background: colorOf(e.category) }" />
          <span class="item-title">
            <b>{{ e.title }}</b>
            <small>{{ e.category }} · {{ e.spent_on }}</small>
          </span>
          <span class="item-amount">{{ money(e.amount) }}</span>
          <button class="del" type="button" :title="'Oʻchirish'" @click="remove(e.id)">×</button>
        </li>
      </ul>
    </section>

    <footer class="foot">
      <code>GET /api/expenses</code> · <code>POST /api/expenses</code> · <code>GET /api/stats</code>
    </footer>
  </main>
</template>
