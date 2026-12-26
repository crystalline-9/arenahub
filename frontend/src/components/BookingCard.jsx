import {
  getBookingStatus,
  canCancelBooking,
} from '../utils/bookings'

import {
  formatDateLabel,
  formatTimeRange,
} from '../utils/dates'

const statusLabels = {
  upcoming: 'Confirmed',
  'in-progress': 'In progress',
  completed: 'Completed',
  cancelled: 'Cancelled',
}

function BookingCard({
  booking,
  now,
  onCancel,
  cancellingId,
  refreshing,
}) {
  const status = getBookingStatus(booking, now)

  const cardStatus = status === 'upcoming' ||
    status === 'in-progress'
    ? 'confirmed'
    : status

  return (
    <article className={`booking-card booking-card--${cardStatus}`}>
      <div className="booking-card__header">
        <p className="eyebrow">
          Reservation #{String(booking.id).padStart(4, '0')}
        </p>

        <span className="booking-card__status">
          {statusLabels[status]}
        </span>
      </div>

      <h3>{booking.facility_name}</h3>

      <div className="booking-card__details">
        <p>{formatDateLabel(booking.start_time)}</p>

        <p>
          {formatTimeRange(
            booking.start_time,
            booking.end_time,
          )} ET
        </p>
      </div>

      {booking.cancelled_at && (
        <p className="booking-card__history">
          Cancelled on {formatDateLabel(booking.cancelled_at)}
        </p>
      )}

      <div className="booking-card__footer">
        <div>
          <p className="eyebrow">Reservation price</p>

          <p className="booking-card__price">
            ${Number(booking.total_price).toFixed(2)} CAD
          </p>
        </div>
      </div>

      {canCancelBooking(booking, now) && (
        <button
          type="button"
          className="btn btn--danger btn--sm"
          disabled={cancellingId !== null || refreshing}
          onClick={() => onCancel(booking)}
        >
          {cancellingId === booking.id
            ? 'Cancelling reservation...'
            : 'Cancel reservation'}
        </button>
      )}
    </article>
  )
}

export default BookingCard
