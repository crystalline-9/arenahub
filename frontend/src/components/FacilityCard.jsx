import { useState } from 'react'

function truncateWords(text, limit = 20) {
  const words = (text || '').trim().split(/\s+/)

  return words.length > limit
    ? `${words.slice(0, limit).join(' ')}...`
    : words.join(' ')
}

function FacilityCard({ facility, onSelect }) {
  const [failedImage, setFailedImage] = useState(null)

  const hasImage =
    facility.image && failedImage !== facility.image

  return (
    <article className="facility-card">
      <div className="facility-card__media">
        {hasImage ? (
          <img
            className="facility-card__image"
            src={facility.image}
            alt={facility.name}
            loading="lazy"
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

      <div className="facility-card__body">
        <p className="facility-card__reference">
          Facility / {String(facility.id).padStart(3, '0')}
        </p>

        <h3 className="facility-card__title">
          {facility.name}
        </h3>

        <p className="facility-card__description">
          {truncateWords(facility.description)}
        </p>

        <p className="facility-card__capacity">
          CAPACITY / {facility.capacity}
        </p>

        <div className="facility-card__footer">
          <div className="facility-card__price">
            ${Number(facility.hourly_rate).toFixed(2)}
            <span className="facility-card__price-unit">
              {' /hr'}
            </span>
          </div>

          <button
            type="button"
            className="btn btn--secondary btn--sm"
            onClick={() => onSelect(facility)}
            aria-label={`Explore ${facility.name}`}
          >
            Explore
            <span className="btn__icon" aria-hidden="true">
              {'↗'}
            </span>
          </button>
        </div>
      </div>
    </article>
  )
}

export default FacilityCard
