import { useEffect, useRef, useState } from 'react'
import AvailabilityPicker from './AvailabilityPicker'

function FacilityDetails({
  facility,
  onClose,
  isAuthenticated,
  bookingRevision,
  onBookingChange,
}) {
  const headingRef = useRef(null)
  const [failedImage, setFailedImage] = useState(null)

  useEffect(() => {
    headingRef.current?.focus()
  }, [facility.id])

  return (
    <section
      className="react-facility-details"
      aria-labelledby="selected-facility-heading"
    >
      <div className="react-facility-details__header">
        <p className="eyebrow">
          ArenaHub / Selected Facility
        </p>

        <button
          type="button"
          className="btn btn--secondary btn--sm"
          onClick={onClose}
        >
          Close
        </button>
      </div>

      <div className="react-facility-details__grid">
        <div className="facility-card__media">
          {facility.image && failedImage !== facility.image ? (
            <img
              className="facility-card__image"
              src={facility.image}
              alt={facility.name}
              onError={() => setFailedImage(facility.image)}
            />
          ) : (
            <div className="facility-card__placeholder">
              {facility.sport.name}
            </div>
          )}

          <span className="facility-card__category">
            {facility.sport.name}
          </span>
        </div>

        <div className="react-facility-details__content">
          <h2
            id="selected-facility-heading"
            ref={headingRef}
            tabIndex={-1}
          >
            {facility.name}
          </h2>

          <p>{facility.description}</p>

          <p className="facility-card__capacity">
            CAPACITY / {facility.capacity}
          </p>

          <div className="facility-card__price">
            ${Number(facility.hourly_rate).toFixed(2)}
            <span className="facility-card__price-unit">
              {' CAD /hr'}
            </span>
          </div>
        </div>
      </div>
      <AvailabilityPicker
        key={facility.id}
        facilityId={facility.id}
        isAuthenticated={isAuthenticated}
        bookingRevision={bookingRevision}
        onBookingChange={onBookingChange}
        hourlyRate={facility.hourly_rate}
      />
    </section>
  )
}

export default FacilityDetails
