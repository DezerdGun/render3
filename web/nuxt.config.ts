export default defineNuxtConfig({
  ssr: process.env.NUXT_STATIC !== 'true',
  compatibilityDate: '2025-01-01',
  devtools: { enabled: false },
  css: ['~/assets/main.css'],
  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:8000',
    },
  },
  app: {
    head: {
      title: 'Xarajat — xarajatlar hisobi',
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
        { name: 'description', content: 'Nuxt va FastAPI asosidagi oddiy xarajat hisobi' },
      ],
    },
  },
})
