import { useEffect, useRef, useState } from 'react'
import { createBooking, getAvailability } from '../api/client'
import { groupSlotsByDate, formatTimeRange } from '../utils/dates'

function AvailabilityPicker({
  facilityId,
  isAuthenticated,
  hourlyRate,
  bookingRevision,
  onBookingChange,
}) {
  const [groups, setGroups] = useState([])
  const [loading, setLoading] = useState(true)
  const [loadedRevision, setLoadedRevision] = useState(null)

  const refreshing =
    !loading && loadedRevision !== bookingRevision
  const [error, setError] = useState(null)
  const [retryCount, setRetryCount] = useState(0)
  const [selectedDate, setSelectedDate] = useState(null)
  const [selectedSlotId, setSelectedSlotId] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [bookingError, setBookingError] = useState(null)
  const [bookingSuccess, setBookingSuccess] = useState(null)
  const submissionLock = useRef(false)

  useEffect(() => {
    const controller = new AbortController()

    getAvailability(facilityId, {
      signal: controller.signal,
    })
      .then((slots) => {
        if (!controller.signal.aborted) {
          const dateGroups = groupSlotsByDate(slots)

          setGroups(dateGroups)
          setError(null)

          setSelectedDate((previous) =>
            dateGroups.some((group) => group.date === previous)
              ? previous
              : dateGroups[0]?.date ?? null,
          )

          setSelectedSlotId(null)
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
  }, [facilityId, bookingRevision, retryCount])

  const activeGroup = groups.find(
    (group) => group.date === selectedDate,
  )

  const selectedSlot = activeGroup?.slots.find(
    (slot) => slot.id === selectedSlotId,
  )

  function handleDateChange(date) {
    setSelectedDate(date)
    setSelectedSlotId(null)
    setBookingError(null)
  }

  async function handleBooking() {
    if (
      !isAuthenticated ||
      !selectedSlot ||
      loading ||
      refreshing ||
      error ||
      submissionLock.current
    ) {
      return
    }

    submissionLock.current = true
    setSubmitting(true)
    setBookingError(null)
    setBookingSuccess(null)

    try {
      const booking = await createBooking(selectedSlot.id)

      setBookingSuccess(booking)
      setSelectedSlotId(null)

      const remainingGroups = groups
        .map((group) => ({
          ...group,
          slots: group.slots.filter(
            (slot) => slot.id !== selectedSlot.id,
          ),
        }))
        .filter((group) => group.slots.length > 0)

      setGroups(remainingGroups)

      if (!remainingGroups.some(
        (group) => group.date === selectedDate,
      )) {
        setSelectedDate(remainingGroups[0]?.date ?? null)
      }
    } catch (err) {
      setBookingError(err.message)
    } finally {
      onBookingChange()
      submissionLock.current = false
      setSubmitting(false)
    }
  }

  return (
    <section
      className="react-availability"
      aria-labelledby="availability-heading"
    >
      <p className="eyebrow">
        ArenaHub / Availability
      </p>

      <h3 id="availability-heading">
        Find your time.
      </h3>

      <p className="text-muted">
        All times are displayed in Eastern Time (ET).
      </p>

      {refreshing && (
        <p className="react-refresh-status" role="status">
          Updating availability...
        </p>
      )}

      {loading && (
        <p role="status">
          Loading available time slots...
        </p>
      )}

      {error && (
        <div className="react-booking-error" role="alert">
          <span>Unable to load availability: {error}</span>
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

      {bookingError && (
        <div className="react-booking-error" role="alert">
          Unable to confirm reservation: {bookingError}
        </div>
      )}

      {bookingSuccess && (
        <div className="react-booking-success" role="status">
          <p className="eyebrow">Reservation confirmed</p>
          <h4>{bookingSuccess.facility_name}</h4>
          <p>Booking reference: #{bookingSuccess.id}</p>
          <p>
            {formatTimeRange(
              bookingSuccess.start_time,
              bookingSuccess.end_time,
            )}
          </p>
          <p>
            Total: ${Number(bookingSuccess.total_price).toFixed(2)} CAD
          </p>
          <a href="/bookings/" className="btn btn--secondary btn--sm">
            View my bookings
          </a>
        </div>
      )}

      {!loading && !error && (
        <>
          {groups.length === 0 ? (
            <p>No available time slots at this facility.</p>
          ) : (
            <>
              <h4>Select your date</h4>

              <div
                className="react-availability__dates"
                role="group"
                aria-label="Available dates"
              >
                {groups.map((group) => (
                  <button
                    key={group.date}
                    type="button"
                    className="react-availability__date"
                    aria-pressed={selectedDate === group.date}
                    disabled={submitting || refreshing}
                    onClick={() => handleDateChange(group.date)}
                  >
                    {group.label}
                  </button>
                ))}
              </div>

              {activeGroup && (
                <>
                  <h4>Available time slots</h4>

                  <div
                    className="react-availability__slots"
                    role="group"
                    aria-label="Available time slots"
                  >
                    {activeGroup.slots.map((slot) => (
                      <button
                        key={slot.id}
                        type="button"
                        className="react-availability__slot"
                        aria-pressed={selectedSlotId === slot.id}
                        disabled={submitting || refreshing}
                        onClick={() => {
                          setSelectedSlotId(slot.id)
                          setBookingError(null)
                        }}
                      >
                        <span>
                          {formatTimeRange(
                            slot.start_time,
                            slot.end_time,
                          )}
                        </span>

                        <span className="react-availability__slot-status">
                          {selectedSlotId === slot.id
                            ? 'Selected'
                            : 'Available'}
                        </span>
                      </button>
                    ))}
                  </div>
                </>
              )}

              {selectedSlot && (
                <div
                  className="react-availability__selection"
                  role="status"
                >
                  <p className="eyebrow">
                    Your selection
                  </p>

                  <h4>{activeGroup.label}</h4>

                  <p>
                    {formatTimeRange(
                      selectedSlot.start_time,
                      selectedSlot.end_time,
                    )}
                  </p>

                  <p className="text-muted">
                    One-hour reservation
                  </p>

                  <p className="facility-card__price">
                    ${Number(hourlyRate).toFixed(2)} CAD
                  </p>

                  {isAuthenticated ? (
                    <>
                      <p className="text-muted">
                        Review your selected date, time and estimated price
                        before confirming your reservation.
                      </p>

                      <p className="text-muted">
                        This is a demonstration platform.
                        No payment will be collected.
                      </p>

                      <button
                        type="button"
                        className="btn btn--primary"
                        disabled={submitting || refreshing}
                        onClick={handleBooking}
                      >
                        {submitting
                          ? 'Confirming reservation...'
                          : 'Confirm reservation'}
                      </button>
                    </>
                  ) : (
                    <a
                      className="btn btn--primary"
                      href="/accounts/login/?next=/explore/"
                    >
                      Log in to reserve
                    </a>
                  )}
                </div>
              )}
            </>
          )}
        </>
      )}
    </section>
  )
}

export default AvailabilityPicker
