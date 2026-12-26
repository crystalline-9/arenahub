import test from 'node:test'
import assert from 'node:assert/strict'

import {
  getDateKey,
  formatDateLabel,
  formatTime,
  formatTimeRange,
  groupSlotsByDate,
} from './dates.js'

test('date keys use the facility timezone', () => {
  assert.equal(
    getDateKey('2026-12-26T17:00:00-05:00'),
    '2026-12-26',
  )
})

test('UTC midnight does not incorrectly change the local date', () => {
  assert.equal(
    getDateKey('2026-12-27T02:00:00Z'),
    '2026-12-26',
  )
})

test('date labels contain the correct local date', () => {
  const label = formatDateLabel('2026-12-26T17:00:00-05:00')

  assert.match(label, /Saturday/)
  assert.match(label, /December/)
  assert.match(label, /26/)
  assert.match(label, /2026/)
})

test('times are formatted in Eastern Time', () => {
  assert.equal(
    formatTime('2026-12-26T22:00:00Z'),
    '5:00 PM',
  )
})

test('summer timestamps account for daylight saving time', () => {
  assert.equal(
    formatTime('2026-07-01T21:00:00Z'),
    '5:00 PM',
  )
})

test('time ranges display both start and end times', () => {
  assert.equal(
    formatTimeRange(
      '2026-12-26T17:00:00-05:00',
      '2026-12-26T18:00:00-05:00',
    ),
    '5:00 PM - 6:00 PM',
  )
})

test('slots are grouped and sorted chronologically', () => {
  const slots = [
    {
      id: 3,
      start_time: '2026-12-27T09:00:00-05:00',
    },
    {
      id: 2,
      start_time: '2026-12-26T18:00:00-05:00',
    },
    {
      id: 1,
      start_time: '2026-12-26T17:00:00-05:00',
    },
  ]

  const groups = groupSlotsByDate(slots)

  assert.equal(groups.length, 2)
  assert.equal(groups[0].date, '2026-12-26')
  assert.deepEqual(groups[0].slots.map(slot => slot.id), [1, 2])
  assert.equal(groups[1].date, '2026-12-27')
  assert.deepEqual(groups[1].slots.map(slot => slot.id), [3])
  assert.deepEqual(slots.map(slot => slot.id), [3, 2, 1])
})

test('empty availability returns no date groups', () => {
  assert.deepEqual(groupSlotsByDate([]), [])
})
