import test from 'node:test'
import assert from 'node:assert/strict'

import {
  getBookingStatus,
  canCancelBooking,
  groupBookings,
} from './bookings.js'

const now = Date.parse('2026-12-27T15:00:00Z')

const upcoming = {
  id: 1,
  status: 'confirmed',
  start_time: '2026-12-27T16:00:00Z',
  end_time: '2026-12-27T17:00:00Z',
  cancelled_at: null,
}

const inProgress = {
  ...upcoming,
  id: 2,
  start_time: '2026-12-27T14:30:00Z',
  end_time: '2026-12-27T15:30:00Z',
}

const completed = {
  ...upcoming,
  id: 3,
  start_time: '2026-12-27T13:00:00Z',
  end_time: '2026-12-27T14:00:00Z',
}

const cancelled = {
  ...upcoming,
  id: 4,
  status: 'cancelled',
  cancelled_at: '2026-12-26T12:00:00Z',
}

test('future confirmed bookings are upcoming', () => {
  assert.equal(getBookingStatus(upcoming, now), 'upcoming')
})

test('started bookings are in progress', () => {
  assert.equal(getBookingStatus(inProgress, now), 'in-progress')
})

test('finished bookings are completed', () => {
  assert.equal(getBookingStatus(completed, now), 'completed')
})

test('cancelled status takes priority over timestamps', () => {
  assert.equal(
    getBookingStatus(cancelled, now),
    'cancelled',
  )
  assert.equal(
    getBookingStatus(cancelled, Date.parse('2026-12-28T00:00:00Z')),
    'cancelled',
  )
})

test('only upcoming confirmed bookings can be cancelled', () => {
  assert.equal(canCancelBooking(upcoming, now), true)
  assert.equal(canCancelBooking(inProgress, now), false)
  assert.equal(canCancelBooking(completed, now), false)
  assert.equal(canCancelBooking(cancelled, now), false)
})

test('cancellation becomes unavailable at the start time', () => {
  const start = Date.parse(upcoming.start_time)

  assert.equal(canCancelBooking(upcoming, start), false)
  assert.equal(getBookingStatus(upcoming, start), 'in-progress')
})

test('booking becomes completed at the end time', () => {
  const end = Date.parse(upcoming.end_time)

  assert.equal(getBookingStatus(upcoming, end), 'completed')
})

test('bookings are grouped into the correct categories', () => {
  const groups = groupBookings(
    [cancelled, upcoming, completed, inProgress],
    now,
  )

  assert.deepEqual(
    groups.active.map((booking) => booking.id),
    [2, 1],
  )

  assert.deepEqual(groups.completed, [completed])
  assert.deepEqual(groups.cancelled, [cancelled])
})

test('grouping does not mutate the original array', () => {
  const bookings = [upcoming, inProgress]

  groupBookings(bookings, now)

  assert.deepEqual(bookings, [upcoming, inProgress])
})

test('empty booking history returns empty groups', () => {
  assert.deepEqual(groupBookings([], now), {
    active: [],
    completed: [],
    cancelled: [],
  })
})
