import { useEffect, useState } from 'react'
import { getAvailability } from '../api/client'
import { groupSlotsByDate, formatTimeRange } from '../utils/dates'

function AvailabilityPicker({ facilityId }) {
  const [groups, setGroups] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [selectedDate, setSelectedDate] = useState(null)
  const [selectedSlotId, setSelectedSlotId] = useState(null)

  useEffect(() => {
    const controller = new AbortController()

    getAvailability(facilityId, {
      signal: controller.signal,
    })
      .then((slots) => {
        if (!controller.signal.aborted) {
          const dateGroups = groupSlotsByDate(slots)

          setGroups(dateGroups)
          setSelectedDate(dateGroups[0]?.date ?? null)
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
          setLoading(false)
        }
      })

    return () => controller.abort()
  }, [facilityId])

  const activeGroup = groups.find(
    (group) => group.date === selectedDate,
  )

  const selectedSlot = activeGroup?.slots.find(
    (slot) => slot.id === selectedSlotId,
  )

  function handleDateChange(date) {
    setSelectedDate(date)
    setSelectedSlotId(null)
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

      {loading && (
        <p role="status">
          Loading available time slots...
        </p>
      )}

      {error && (
        <p role="alert">
          Unable to load availability: {error}
        </p>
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
                        onClick={() => setSelectedSlotId(slot.id)}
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
