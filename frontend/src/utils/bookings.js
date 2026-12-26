export function getBookingStatus(booking, now = Date.now()) {
  if (booking.status === 'cancelled') {
    return 'cancelled'
  }

  if (new Date(booking.end_time).getTime() <= now) {
    return 'completed'
  }

  if (new Date(booking.start_time).getTime() <= now) {
    return 'in-progress'
  }

  return 'upcoming'
}

export function canCancelBooking(booking, now = Date.now()) {
  return (
    booking.status === 'confirmed' &&
    getBookingStatus(booking, now) === 'upcoming'
  )
}

export function groupBookings(bookings, now = Date.now()) {
  const groups = {
    active: [],
    completed: [],
    cancelled: [],
  }

  for (const booking of bookings) {
    const status = getBookingStatus(booking, now)

    if (status === 'cancelled') {
      groups.cancelled.push(booking)
    } else if (status === 'completed') {
      groups.completed.push(booking)
    } else {
      groups.active.push(booking)
    }
  }

  groups.active.sort(
    (a, b) => new Date(a.start_time) - new Date(b.start_time),
  )

  groups.completed.sort(
    (a, b) => new Date(b.end_time) - new Date(a.end_time),
  )

  groups.cancelled.sort(
    (a, b) => new Date(b.cancelled_at) - new Date(a.cancelled_at),
  )

  return groups
}
