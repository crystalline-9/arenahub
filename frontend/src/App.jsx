import { useEffect, useState } from 'react'
import { getFacilities } from './api/client'
import './App.css'

function App() {
  const [facilities, setFacilities] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const controller = new AbortController()

    getFacilities({ signal: controller.signal })
      .then((data) => {
        if (!controller.signal.aborted) {
          setFacilities(data)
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
  }, [])

  return (
    <section className="react-explorer">
      <p className="eyebrow">
        ArenaHub / Interactive Explorer
      </p>

      <h1>
        Find your <span className="text-accent">arena.</span>
      </h1>

      <p className="text-muted">
        Discover facilities, explore availability and reserve your time.
      </p>

      <div className="react-explorer__status" role="status">
        {loading && <p>Connecting to ArenaHub API...</p>}

        {error && <p>API error: {error}</p>}

        {!loading && !error && (
          <>
            <p>
              API connection successful. {facilities.length} facilities retrieved.
            </p>

            <ul>
              {facilities.map((facility) => (
                <li key={facility.id}>
                  {facility.name} - {facility.sport.name}
                </li>
              ))}
            </ul>
          </>
        )}
      </div>
    </section>
  )
}

export default App
