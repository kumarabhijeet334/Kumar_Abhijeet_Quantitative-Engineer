import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('cw_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Auto logout on 401
api.interceptors.response.use(
  (r) => r,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('cw_token')
      localStorage.removeItem('cw_user')
      window.location.reload()
    }
    return Promise.reject(err)
  }
)

export const authApi = {
  login: (username, password) => {
    const form = new FormData()
    form.append('username', username)
    form.append('password', password)
    return api.post('/auth/token', form)
  },
  getDemoCredentials: () => api.get('/demo-credentials'),
}

export const chatApi = {
  query: (messages) => api.post('/chat/query', { messages }),
}

export const analyticsApi = {
  topMovies: (year, limit = 10) =>
    api.get('/analytics/top-movies', { params: { year, limit } }),
  genrePerformance: () => api.get('/analytics/genre-performance'),
  cityEngagement: (month, year) =>
    api.get('/analytics/city-engagement', { params: { month, year } }),
  marketingChannels: (year) =>
    api.get('/analytics/marketing-channels', { params: { year } }),
  trending: (recent_start = '2025-01-01') =>
    api.get('/analytics/trending', { params: { recent_start, limit: 10 } }),
  sentiment: () => api.get('/analytics/sentiment'),
  health: () => api.get('/health', { baseURL: '' }),
}

export default api
