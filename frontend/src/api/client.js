const API_BASE = '/api/'

export class ApiError extends Error {
  constructor(message, status, data = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.data = data
  }
}

function getCsrfToken() {
  const cookie = document.cookie
    .split(';')
    .map((item) => item.trim())
    .find((item) => item.startsWith('csrftoken='))

  return cookie
    ? decodeURIComponent(cookie.slice('csrftoken='.length))
    : null
}

export async function apiRequest(
  path,
  { method = 'GET', body, signal } = {},
) {
  const url = new URL(path, window.location.origin)

  if (
    url.origin !== window.location.origin ||
    !url.pathname.startsWith(API_BASE)
  ) {
    throw new Error('Invalid API URL.')
  }

  const requestMethod = method.toUpperCase()

  const headers = {
    Accept: 'application/json',
  }

  const options = {
    method: requestMethod,
    headers,
    credentials: 'same-origin',
    redirect: 'error',
    signal,
  }

  if (!['GET', 'HEAD', 'OPTIONS', 'TRACE'].includes(requestMethod)) {
    const csrfToken = getCsrfToken()

    if (!csrfToken) {
      throw new ApiError(
        'Security token unavailable. Refresh the page and try again.',
        403,
      )
    }

    headers['X-CSRFToken'] = csrfToken
  }

  if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    options.body = JSON.stringify(body)
  }

  const response = await fetch(url, options)

  const contentType = response.headers.get('content-type') || ''

  const data = contentType.includes('application/json')
    ? await response.json()
    : null

  if (!response.ok) {
    throw new ApiError(
      data?.detail || `Request failed (${response.status}).`,
      response.status,
      data,
    )
  }

  return data
}

export async function getAllPages(path, { signal } = {}) {
  const results = []
  const visited = new Set()
  let next = path

  while (next) {
    const url = new URL(next, window.location.origin)

    if (visited.has(url.href)) {
      throw new Error('Repeated pagination URL detected.')
    }

    visited.add(url.href)

    const page = await apiRequest(url.href, { signal })

    if (!page || !Array.isArray(page.results)) {
      throw new Error('Invalid paginated API response.')
    }

    results.push(...page.results)

    next = page.next
  }

  return results
}

export function getFacilities({ sport, signal } = {}) {
  const params = new URLSearchParams()

  if (sport) {
    params.set('sport', sport)
  }

  const query = params.toString()
  const path = `/api/facilities/${query ? `?${query}` : ''}`

  return getAllPages(path, { signal })
}

export function getFacility(id, { signal } = {}) {
  return apiRequest(`/api/facilities/${id}/`, { signal })
}

export function getAvailability(id, { signal } = {}) {
  return getAllPages(`/api/facilities/${id}/availability/`, { signal })
}

export function getBookings({ signal } = {}) {
  return getAllPages('/api/bookings/', { signal })
}

export function createBooking(slotId) {
  return apiRequest('/api/bookings/', {
    method: 'POST',
    body: {
      time_slot: slotId,
    },
  })
}

export function cancelBooking(id) {
  return apiRequest(`/api/bookings/${id}/cancel/`, {
    method: 'POST',
  })
}
