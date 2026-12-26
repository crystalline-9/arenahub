# ArenaHub REST API

## Overview

ArenaHub exposes a REST API using Django REST Framework.

The API supports public facility discovery and availability
queries, alongside authenticated reservation management.

Base URL for local development:

    http://127.0.0.1:8000/api/

The API and Django website share the same database and
reservation service layer.

## Architecture

    Client
      |
      v
    URL routing
      |
      v
    Authentication and permissions
      |
      v
    API views and serializers
      |
      v
    Business services (reservation operations)
      |
      v
    Django ORM
      |
      v
    Database

Reservation creation and cancellation reuse the existing
functions in bookings/services.py.

Public read operations use filtered ORM querysets.

## Authentication

The API uses Django REST Framework SessionAuthentication.

Public facility endpoints explicitly permit anonymous access.
Reservation endpoints require an authenticated Django session.

Users authenticate through the existing website login:

    /accounts/login/

Authenticated unsafe requests, including POST requests,
require valid CSRF protection.

For same-origin JavaScript requests, include the session
cookie and supply the CSRF token in the X-CSRFToken header.

Authentication establishes identity. Authorization and
queryset filtering restrict access to owned reservations.

## Endpoint Reference

| Method | Endpoint | Access |
| --- | --- | --- |
| GET | /api/facilities/ | Public |
| GET | /api/facilities/{id}/ | Public |
| GET | /api/facilities/{id}/availability/ | Public |
| GET | /api/bookings/ | Authenticated |
| POST | /api/bookings/ | Authenticated |
| POST | /api/bookings/{id}/cancel/ | Authenticated |

HEAD and OPTIONS are also supported where provided by
Django REST Framework.

## Facility Directory

    GET /api/facilities/

Returns active facilities ordered by name.

Optional case-insensitive sport filtering:

    GET /api/facilities/?sport=Hockey

Example facility representation:

    {
        "id": 1,
        "name": "Northpoint Ice Arena",
        "description": "Example facility description.",
        "sport": {
            "id": 1,
            "name": "Hockey",
            "description": "Team sport played on ice."
        },
        "hourly_rate": "150.00",
        "capacity": 200,
        "image": "/static/images/northpoint-ice-arena.webp"
    }

Prices are decimal strings representing Canadian dollars.

The image field returns a resolved, read-only image URL.
Explicitly stored external URLs take priority over matching
local WebP assets. If neither exists, an empty string is returned.

Local image URLs are relative to the application origin.
Django templates and REST API serializers share the same
image resolution utility.

## Facility Detail

    GET /api/facilities/{id}/

Returns a single active facility.

Inactive or nonexistent facilities return HTTP 404.

## Facility Availability

    GET /api/facilities/{id}/availability/

Returns active, future time slots belonging to an active
facility, excluding slots with confirmed reservations.

Cancelled reservations do not prevent a slot from being
reserved again.

Example time slot:

    {
        "id": 517,
        "facility": 1,
        "start_time": "2026-12-26T09:00:00-05:00",
        "end_time": "2026-12-26T10:00:00-05:00"
    }

Public availability responses do not expose customer
identities or reservation records.

Availability is a snapshot. A slot must be validated
again when a reservation is submitted.

## Reservation History

    GET /api/bookings/

Returns reservations owned by the authenticated user,
ordered by creation time and ID, newest first.

Confirmed and cancelled reservations are included.

Example reservation:

    {
        "id": 21,
        "time_slot": 517,
        "facility_name": "Northpoint Ice Arena",
        "start_time": "2026-12-26T09:00:00-05:00",
        "end_time": "2026-12-26T10:00:00-05:00",
        "status": "confirmed",
        "total_price": "150.00",
        "created_at": "2026-12-25T17:00:00-05:00",
        "cancelled_at": null
    }

Completed reservations retain their confirmed status.
Completion is derived from the time slot end time.

## Create Reservation

    POST /api/bookings/

Content-Type: application/json

Request body:

    {
        "time_slot": 517
    }

The time_slot field must be a positive integer.

The server determines:

- Reservation owner
- Reservation price
- Reservation status
- Time slot availability
- Facility eligibility

Additional undeclared input fields are ignored.

Successful creation returns HTTP 201 and the complete
reservation representation.

Business-rule violations return HTTP 400.

## Cancel Reservation

    POST /api/bookings/{id}/cancel/

No request body is required.

Only the reservation owner may cancel an upcoming
confirmed reservation.

Cancellation preserves the original reservation record,
updates its status and records the cancellation timestamp.

Successful cancellation returns HTTP 200 and the updated
reservation representation.

Nonexistent reservations and reservations owned by another
user return HTTP 404.

Repeated cancellation and cancellation after the time slot
has started return HTTP 400.

## Pagination

Collection endpoints use page-number pagination with
10 records per page.

Example response structure:

    {
        "count": 12,
        "next": "http://127.0.0.1:8000/api/bookings/?page=2",
        "previous": null,
        "results": []
    }

The results array contains the records for the current page.

Clients can follow the next and previous URLs or supply
the page query parameter directly.

## HTTP Status Codes

| Code | Meaning |
| --- | --- |
| 200 | Successful retrieval or cancellation |
| 201 | Reservation created |
| 400 | Invalid input or business-rule violation |
| 403 | Authentication, permission or CSRF failure |
| 404 | Resource unavailable or not owned by requester |
| 405 | Unsupported HTTP method |

Invalid pagination pages may also return HTTP 404.

## Security and Data Integrity

- Authenticated access to private reservation operations.
- Ownership-based queryset filtering.
- Explicit serializer fields.
- Server-controlled pricing and reservation ownership.
- Shared transactional reservation services.
- Database constraint preventing multiple confirmed
  reservations for the same time slot.
- CSRF enforcement for authenticated session requests.
- Historical reservation preservation.

## Testing

Run from the backend directory:

    python manage.py test facilities.test_api
    python manage.py test bookings.test_api
    python manage.py test

Day 5 verification:

- Public API tests: 12 passed.
- Private API tests: 20 passed.
- Complete project suite: 127 passed.
- Django system checks: zero issues.

## Current Limitations

- Development uses SQLite.
- Concurrent reservation behaviour requires further
  verification against a production database.
- API throttling is not configured.
- Token-based authentication is not implemented.
- Cross-origin client access is not configured.
- API versioning is not implemented.
- Production static image delivery requires deployment verification.
- Business-rule errors currently use HTTP 400 rather than
  separate conflict-specific response codes.
- Automated tests do not constitute a comprehensive
  security audit.
- No payment processing is implemented.

ArenaHub is an educational portfolio project and is not
currently intended for production reservation processing.
