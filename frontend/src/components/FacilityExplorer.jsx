import { useEffect, useState } from 'react'
import { getFacilities } from '../api/client'
import FacilityCard from './FacilityCard'
import FacilityDetails from './FacilityDetails'

function FacilityExplorer({
  isAuthenticated,
  bookingRevision,
  onBookingChange,
}) {
  const [facilities, setFacilities] = useState([])
  const [sports, setSports] = useState([])
  const [selectedSport, setSelectedSport] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [retryCount, setRetryCount] = useState(0)
  const [selectedFacility, setSelectedFacility] = useState(null)

  useEffect(() => {
    const controller = new AbortController()

    getFacilities({
      sport: selectedSport,
      signal: controller.signal,
    })
      .then((data) => {
        if (!controller.signal.aborted) {
          setFacilities(data)

          if (!selectedSport) {
            const categories = [
              ...new Set(data.map((facility) => facility.sport.name)),
            ].sort()

            setSports(categories)
          }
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
  }, [selectedSport, retryCount])

  function handleSportChange(sport) {
    if (sport === selectedSport) {
      return
    }

    setLoading(true)
    setError(null)
    setSelectedFacility(null)
    setSelectedSport(sport)
  }

  return (
    <section className="react-explorer facility-directory">
      <p className="eyebrow">
        ArenaHub / Interactive Explorer
      </p>

      <h1>
        Find your <span className="text-accent">arena.</span>
      </h1>

      <p className="text-muted">
        Discover facilities, explore availability and reserve your time.
      </p>

      <div className="facility-filters">
        <div className="facility-filters__field">
          <label htmlFor="explorer-sport">Filter by sport</label>

          <select
            id="explorer-sport"
            value={selectedSport}
            onChange={(event) => handleSportChange(event.target.value)}
          >
            <option value="">All sports</option>

            {sports.map((sport) => (
              <option key={sport} value={sport}>
                {sport}
              </option>
            ))}
          </select>
        </div>

        <button
          type="button"
          className="btn btn--secondary"
          onClick={() => handleSportChange('')}
        >
          Reset
        </button>
      </div>

      {loading && (
        <div className="react-explorer__status" role="status">
          Loading facilities...
        </div>
      )}

      {error && (
        <div className="react-explorer__status" role="alert">
          <span>Unable to load facilities: {error}</span>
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

      {!loading && !error && (
        <>
          <div className="react-explorer__status" role="status">
            {facilities.length} {facilities.length === 1
              ? 'facility'
              : 'facilities'} available to explore.


          </div>

          {selectedFacility && (
            <FacilityDetails
              key={selectedFacility.id}
              facility={selectedFacility}
              isAuthenticated={isAuthenticated}
              bookingRevision={bookingRevision}
              onBookingChange={onBookingChange}
              onClose={() => {
                setSelectedFacility(null)
                document.getElementById('explorer-sport')?.focus()
              }}
            />
          )}

          {facilities.length === 0 ? (
            <p>No facilities match your selection.</p>
          ) : (
            <div className="facility-grid">
              {facilities.map((facility) => (
                <FacilityCard
                  key={facility.id}
                  facility={facility}
                  onSelect={setSelectedFacility}
                />
              ))}
            </div>
          )}
        </>
      )}
    </section>
  )
}

export default FacilityExplorer
