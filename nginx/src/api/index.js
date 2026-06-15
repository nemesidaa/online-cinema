const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

async function request(path, options = {}) {
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    credentials: 'include',
    ...options,
    headers,
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new Error(data.error || `HTTP ${response.status}`)
  }

  return data
}

function buildQuery(params) {
  const searchParams = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      searchParams.set(key, String(value))
    }
  })
  const query = searchParams.toString()
  return query ? `?${query}` : ''
}

export const api = {
  login(email, password) {
    return request('/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    })
  },

  register(email, password) {
    return request('/register', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    })
  },

  refreshAccess() {
    return request('/access', { method: 'PATCH' })
  },

  logout() {
    return request('/logout', { method: 'POST' })
  },

  getMovies({ search = '', page = 1, limit = 10, genre = '', year = '' } = {}) {
    return request(`/movies${buildQuery({ search, page, limit, genre, year })}`)
  },

  getMovie(id) {
    return request(`/movies/${id}`)
  },

  getMovieReviews(movieId, { page = 1, limit = 10 } = {}) {
    return request(`/movies/${movieId}/reviews${buildQuery({ page, limit })}`)
  },

  createReview(movieId, { rating, desc }) {
    return request(`/movies/${movieId}/reviews`, {
      method: 'POST',
      body: JSON.stringify({ rating, desc }),
    })
  },

  getProducts() {
    return request('/products')
  },

  getProfile() {
    return request('/profile')
  },

  getFavorites() {
    return request('/favorites')
  },

  addToFavorites(movieId) {
    return request(`/favorites/${movieId}`, { method: 'POST' })
  },
}
