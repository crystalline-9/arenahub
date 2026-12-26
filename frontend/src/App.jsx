import { useState } from 'react'
import FacilityExplorer from './components/FacilityExplorer'
import BookingHistory from './components/BookingHistory'
import './App.css'

function App({ isAuthenticated }) {
  const [bookingRevision, setBookingRevision] = useState(0)

  function handleBookingChange() {
    setBookingRevision((previous) => previous + 1)
  }

  return (
    <>
      <FacilityExplorer
        isAuthenticated={isAuthenticated}
        bookingRevision={bookingRevision}
        onBookingChange={handleBookingChange}
      />

      {isAuthenticated && (
        <BookingHistory
          bookingRevision={bookingRevision}
          onBookingChange={handleBookingChange}
        />
      )}
    </>
  )
}

export default App
