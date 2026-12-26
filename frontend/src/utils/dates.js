export const FACILITY_TIME_ZONE = 'America/Toronto'

const dateKeyFormatter = new Intl.DateTimeFormat('en-CA', {
  timeZone: FACILITY_TIME_ZONE,
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
})

const dateLabelFormatter = new Intl.DateTimeFormat('en-CA', {
  timeZone: FACILITY_TIME_ZONE,
  weekday: 'long',
  month: 'long',
  day: 'numeric',
  year: 'numeric',
})

const timeFormatter = new Intl.DateTimeFormat('en-US', {
  timeZone: FACILITY_TIME_ZONE,
  hour: 'numeric',
  minute: '2-digit',
  hour12: true,
})

export function getDateKey(timestamp) {
  const parts = dateKeyFormatter.formatToParts(new Date(timestamp))

  const values = Object.fromEntries(
    parts.map(({ type, value }) => [type, value]),
  )

  return `${values.year}-${values.month}-${values.day}`
}

export function formatDateLabel(timestamp) {
  return dateLabelFormatter.format(new Date(timestamp))
}

export function formatTime(timestamp) {
  return timeFormatter.format(new Date(timestamp))
}

export function formatTimeRange(start, end) {
  return `${formatTime(start)} - ${formatTime(end)}`
}

export function groupSlotsByDate(slots) {
  const groups = new Map()

  const sortedSlots = [...slots].sort(
    (a, b) => new Date(a.start_time) - new Date(b.start_time),
  )

  for (const slot of sortedSlots) {
    const date = getDateKey(slot.start_time)

    if (!groups.has(date)) {
      groups.set(date, [])
    }

    groups.get(date).push(slot)
  }

  return Array.from(groups, ([date, slots]) => ({
    date,
    label: formatDateLabel(slots[0].start_time),
    slots,
  }))
}
