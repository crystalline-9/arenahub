# ArenaHub — Development Log

## Day 1 — Planning and Architecture

Status: Complete

- Defined project requirements and MVP scope.
- Designed the relational database.
- Documented application architecture.
- Initialized the Git repository and Django project.

## Day 2 — Database and Administration

Status: Complete

- Implemented Sport, Facility, TimeSlot and Booking models.
- Configured database relationships and constraints.
- Configured the Django administrative interface.
- Implemented fictional demonstration data.
- Completed 35 automated tests.

## Day 3 — Public Interface

Status: Complete

- Established a reusable visual design system.
- Implemented shared templates and navigation.
- Created the homepage and facility directory.
- Implemented sport filtering and facility detail pages.
- Implemented dynamic time slot availability.
- Optimized fictional facility imagery.
- Performed responsive and keyboard navigation checks.
- Completed 51 cumulative automated tests.

## Day 4 — Authentication and Reservations

Status: Complete

### Implemented functionality

- User registration, login and logout.
- Session-based authentication.
- Authentication-aware navigation.
- Reusable transactional booking services.
- Reservation confirmation interface.
- Personal reservation dashboard.
- Upcoming, completed and cancelled reservation history.
- Reservation cancellation and rebooking.
- Application success and error notifications.

### Business rules and security

- Reservations require an authenticated, active user.
- Users can only manage their own reservations.
- Duplicate confirmed reservations are prohibited.
- Expired and inactive time slots cannot be reserved.
- Reservations cannot be cancelled after their start time.
- Cancellation preserves historical reservation records.
- Reservation prices are stored at the time of booking.
- Cancellation requires POST and CSRF protection.

### Automated verification

| Test category | Passing tests |
|---|---:|
| Facility models | 18 |
| Booking models | 13 |
| Demonstration data | 4 |
| Public views | 16 |
| Booking services | 18 |
| Authentication integration | 9 |
| Reservation integration | 17 |
| Total | 95 |

Django system checks: No issues identified.

All 95 automated tests passed.

### Known limitations

- SQLite is used for local development.
- Concurrent reservation behaviour requires further
  verification with a production database.
- An intermittent browser CSRF error was observed during
  development. Its exact cause remains unconfirmed.
  Subsequent cancellation requests and explicit CSRF
  integration tests passed.
- No payment processing is implemented.
- Production deployment and security configuration
  remain outside the completed milestone.
- Deferred enhancements are tracked in backlog.md.

### Milestone outcome

ArenaHub is now a functional, locally running full-stack
Django web application with persistent data, authentication,
facility discovery and a complete reservation lifecycle.

The next milestone introduces a REST API using Django
REST Framework and the existing application services.

## Day 5 - REST API Development

Date: 2026-12-25

### Completed

- Configured Django REST Framework.
- Established centralized and application-specific API routing.
- Implemented public facility list and detail endpoints.
- Implemented public availability queries.
- Added case-insensitive sport filtering.
- Configured page-number pagination.
- Implemented authenticated reservation history.
- Implemented reservation creation and cancellation endpoints.
- Reused existing transactional reservation services.
- Verified ownership isolation and server-controlled pricing.
- Verified session authentication and CSRF enforcement.
- Created API contract documentation.

### Automated Testing

| Test category | Passing tests |
| --- | ---: |
| Facility models | 18 |
| Booking models | 13 |
| Demo data | 4 |
| Public website views | 16 |
| Booking services | 18 |
| Authentication views | 9 |
| Reservation views | 17 |
| Public REST API | 12 |
| Private REST API | 20 |
| Total | 127 |

Full test suite passed in 6.223 seconds.
Django system checks reported zero issues.

### Architectural Decisions

- Reuse business services across HTML and REST interfaces.
- Separate reservation input and output serializers.
- Require authentication by default.
- Explicitly permit anonymous access to public resources.
- Filter private reservations by authenticated owner.
- Preserve cancelled reservations instead of deleting them.
- Use same-origin session authentication for the initial
  React integration.

### Deferred Work

- Expose resolved local facility image URLs through the API.
- Production database and concurrent reservation testing.
- API throttling and production security review.
- API versioning and alternative authentication mechanisms
  if required by future clients.

### Next Milestone

Day 6: React integration and end-to-end application testing.

