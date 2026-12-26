import test from 'node:test'
import assert from 'node:assert/strict'

import {
  apiRequest,
  ApiError,
  getAllPages,
  getFacilities,
  getFacility,
  getAvailability,
  getBookings,
  createBooking,
  cancelBooking,
} from './client.js'

globalThis.window = {
  location: {
    origin: 'http://127.0.0.1:8000',
  },
}

globalThis.document = {
  cookie: 'csrftoken=test-token',
}

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      'Content-Type': 'application/json',
    },
  })
}

test('GET requests retrieve JSON and include session credentials', async (t) => {
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    assert.equal(url.pathname, '/api/facilities/')
    assert.equal(options.method, 'GET')
    assert.equal(options.credentials, 'same-origin')
    assert.equal(options.headers.Accept, 'application/json')

    return jsonResponse({ results: [] })
  })

  const data = await apiRequest('/api/facilities/')

  assert.deepEqual(data, { results: [] })
})

test('external API URLs are rejected', async () => {
  await assert.rejects(
    apiRequest('https://example.com/api/facilities/'),
    /Invalid API URL/,
  )
})

test('URLs outside the API namespace are rejected', async () => {
  await assert.rejects(
    apiRequest('/admin/'),
    /Invalid API URL/,
  )
})

test('pagination combines records from multiple pages', async (t) => {
  const fetchMock = t.mock.method(globalThis, 'fetch', async (url) => {
    if (url.searchParams.get('page') === '2') {
      return jsonResponse({
        results: [{ id: 2 }],
        next: null,
      })
    }

    return jsonResponse({
      results: [{ id: 1 }],
      next: '/api/facilities/?page=2',
    })
  })

  const results = await getAllPages('/api/facilities/')

  assert.deepEqual(results, [{ id: 1 }, { id: 2 }])
  assert.equal(fetchMock.mock.callCount(), 2)
})

test('repeated pagination URLs are rejected', async (t) => {
  t.mock.method(globalThis, 'fetch', async () =>
    jsonResponse({
      results: [],
      next: '/api/facilities/',
    }),
  )

  await assert.rejects(
    getAllPages('/api/facilities/'),
    /Repeated pagination URL/,
  )
})

test('facility filtering includes the sport parameter', async (t) => {
  t.mock.method(globalThis, 'fetch', async (url) => {
    assert.equal(url.searchParams.get('sport'), 'Ice Hockey')

    return jsonResponse({
      results: [],
      next: null,
    })
  })

  assert.deepEqual(
    await getFacilities({ sport: 'Ice Hockey' }),
    [],
  )
})

test('facility detail uses the correct endpoint', async (t) => {
  t.mock.method(globalThis, 'fetch', async (url) => {
    assert.equal(url.pathname, '/api/facilities/1/')
    return jsonResponse({ id: 1 })
  })

  assert.deepEqual(await getFacility(1), { id: 1 })
})

test('availability uses the correct endpoint', async (t) => {
  t.mock.method(globalThis, 'fetch', async (url) => {
    assert.equal(url.pathname, '/api/facilities/1/availability/')
    return jsonResponse({ results: [], next: null })
  })

  assert.deepEqual(await getAvailability(1), [])
})

test('booking history uses the correct endpoint', async (t) => {
  t.mock.method(globalThis, 'fetch', async (url) => {
    assert.equal(url.pathname, '/api/bookings/')
    return jsonResponse({ results: [], next: null })
  })

  assert.deepEqual(await getBookings(), [])
})

test('booking creation includes JSON and CSRF protection', async (t) => {
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    assert.equal(url.pathname, '/api/bookings/')
    assert.equal(options.method, 'POST')
    assert.equal(options.headers['X-CSRFToken'], 'test-token')
    assert.equal(options.headers['Content-Type'], 'application/json')
    assert.deepEqual(JSON.parse(options.body), { time_slot: 42 })

    return jsonResponse({ id: 1, status: 'confirmed' }, 201)
  })

  const booking = await createBooking(42)

  assert.equal(booking.status, 'confirmed')
})

test('booking cancellation uses POST and includes CSRF protection', async (t) => {
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    assert.equal(url.pathname, '/api/bookings/1/cancel/')
    assert.equal(options.method, 'POST')
    assert.equal(options.headers['X-CSRFToken'], 'test-token')

    return jsonResponse({ id: 1, status: 'cancelled' })
  })

  const booking = await cancelBooking(1)

  assert.equal(booking.status, 'cancelled')
})

test('unsafe requests without a CSRF token are rejected', async (t) => {
  const originalCookie = document.cookie
  document.cookie = ''

  t.after(() => {
    document.cookie = originalCookie
  })

  const fetchMock = t.mock.method(globalThis, 'fetch', async () => {
    throw new Error('Unexpected network request')
  })

  await assert.rejects(
    createBooking(42),
    { name: 'ApiError', status: 403 },
  )

  assert.equal(fetchMock.mock.callCount(), 0)
})

test('API errors preserve HTTP status and response details', async (t) => {
  t.mock.method(globalThis, 'fetch', async () =>
    jsonResponse({ detail: 'This slot is already booked.' }, 400),
  )

  await assert.rejects(
    createBooking(42),
    (error) => {
      assert.ok(error instanceof ApiError)
      assert.equal(error.status, 400)
      assert.equal(error.message, 'This slot is already booked.')
      return true
    },
  )
})
