import { useEffect, useRef, useState } from 'react'
import { cancelBooking, getBookings } from '../api/client'
import { canCancelBooking, groupBookings } from '../utils/bookings'
import BookingCard from './BookingCard'

function BookingHistory({
  bookingRevision,
  onBookingChange,
}) {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [loadedRevision, setLoadedRevision] = useState(null)

  const refreshing =
    !loading && loadedRevision !== bookingRevision
  const [error, setError] = useState(null)
  const [retryCount, setRetryCount] = useState(0)
  const [now, setNow] = useState(() => Date.now())
  const [cancellingId, setCancellingId] = useState(null)
  const [cancellationError, setCancellationError] = useState(null)
  const [cancellationSuccess, setCancellationSuccess] = useState(null)
  const cancellationLock = useRef(false)

  useEffect(() => {
    const controller = new AbortController()

    getBookings({ signal: controller.signal })
      .then((data) => {
        if (!controller.signal.aborted) {
          setBookings(data)
          setError(null)
        }
      })
      .catch((err) => {
        if (!controller.signal.aborted) {
          setError(err.message)
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoadedRevision(bookingRevision)
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [bookingRevision, retryCount])

  useEffect(() => {
    const timer = window.setInterval(() => {
      setNow(Date.now())
    }, 30000)

    return () => window.clearInterval(timer)
  }, [])

  async function handleCancel(booking) {
    if (
      cancellationLock.current ||
      loading ||
      refreshing ||
      error ||
      !canCancelBooking(booking, Date.now())
    ) {
      return
    }

    const confirmed = window.confirm(
      `Cancel your reservation at ${booking.facility_name}?`,
    )

    if (!confirmed) {
      return
    }

    cancellationLock.current = true
    setCancellingId(booking.id)
    setCancellationError(null)
    setCancellationSuccess(null)

    try {
      const updatedBooking = await cancelBooking(booking.id)

      setBookings((previous) =>
        previous.map((item) =>
          item.id === updatedBooking.id
            ? updatedBooking
            : item,
        ),
      )

      setCancellationSuccess(
        `Reservation #${updatedBooking.id} at ${updatedBooking.facility_name} has been cancelled.`,
      )
    } catch (err) {
      setCancellationError(err.message)
    } finally {
      onBookingChange()
      cancellationLock.current = false
      setCancellingId(null)
    }
  }

  const groups = groupBookings(bookings, now)

  const sections = [
    {
      key: 'active',
      title: 'Active reservations',
      empty: 'You have no active reservations.',
    },
    {
      key: 'completed',
      title: 'Completed reservations',
      empty: 'You have no completed reservations.',
    },
    {
      key: 'cancelled',
      title: 'Cancelled reservations',
      empty: 'You have no cancelled reservations.',
    },
  ]

  return (
    <section
      className="react-booking-history"
      aria-labelledby="booking-history-heading"
    >
      <p className="eyebrow">
        ArenaHub / Your Reservations
      </p>

      <h2 id="booking-history-heading">
        My <span className="text-accent">bookings.</span>
      </h2>

      <p className="text-muted">
        Manage your reservations and review your booking history.
        All times are Eastern Time.
      </p>

      {refreshing && (
        <p className="react-refresh-status" role="status">
          Updating your reservations...
        </p>
      )}

      {loading && (
        <div className="react-explorer__status" role="status">
          Loading your reservations...
        </div>
      )}

      {error && (
        <div className="react-booking-error" role="alert">
          <span>Unable to load your reservations: {error}</span>
          <button
            type="button"
            className="btn btn--secondary btn--sm react-retry-button"
            onClick={() => {
              setError(null)
              setLoading(true)
              setRetryCount((previous) => previous + 1)
            }}
          >
            Try again
          </button>
        </div>
      )}

      {cancellationSuccess && (
        <div className="react-booking-success" role="status">
          {cancellationSuccess}
        </div>
      )}

      {cancellationError && (
        <div className="react-booking-error" role="alert">
          Unable to cancel reservation: {cancellationError}
        </div>
      )}

      {!loading && !error && (
        <>
          <div className="react-booking-history__stats">
            {sections.map((section) => (
              <div
                key={section.key}
                className="react-booking-history__stat"
              >
                <strong>{groups[section.key].length}</strong>
                <span>{section.key}</span>
              </div>
            ))}
          </div>

          {sections.map((section) => (
            <section
              key={section.key}
              className="react-booking-history__group"
              aria-labelledby={`booking-group-${section.key}`}
            >
              <h3 id={`booking-group-${section.key}`}>
                {section.title}
              </h3>

              {groups[section.key].length === 0 ? (
                <p className="text-muted">{section.empty}</p>
              ) : (
                <div className="booking-grid">
                  {groups[section.key].map((booking) => (
                    <BookingCard
                      key={booking.id}
                      booking={booking}
                      now={now}
                      onCancel={handleCancel}
                      cancellingId={cancellingId}
                      refreshing={refreshing}
                    />
                  ))}
                </div>
              )}
            </section>
          ))}
        </>
      )}
    </section>
  )
}

export default BookingHistory
