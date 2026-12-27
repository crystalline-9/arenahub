# ArenaHub React Integration

## Objective

Introduce a React-based interactive facility explorer
that consumes the existing ArenaHub REST API.

The existing Django website remains functional and
independent of the React interface.

## Architectural Decision

Use embedded React with Vite build tooling rather than
replacing the existing Django website with a separate
single-page application.

The React application is served through Django
under the same origin as the REST API.

## Application Entry Point

    /explore/

## Technology Stack

- React
- Vite
- JavaScript Fetch API
- Django REST Framework
- Django session authentication
- CSRF protection
- Existing ArenaHub CSS design system

## Functional Scope

- Retrieve and display active facilities.
- Filter facilities by sport.
- Retrieve and select available time slots.
- Create authenticated reservations.
- Retrieve personal reservation history.
- Cancel eligible reservations.
- Handle loading, error, empty and success states.

## Security Boundaries

React is responsible for presentation and interaction.

Django remains responsible for authentication,
authorization, validation, pricing, reservation
ownership and database integrity.

Client-side validation supplements but does not
replace server-side validation.

Authenticated modification requests must include
valid CSRF protection.

## Repository Organization

React source code resides in the frontend directory.

Compiled assets are served through Django static
files.

Source code and dependency lockfiles are tracked
in Git. Installed dependencies and generated build
artifacts will be excluded.

## API Integration

The React interface consumes the existing REST API
documented in docs/api.md.

Facility image resolution is exposed through the API using
a shared backend utility. React consumes the resolved image
URL without duplicating image resolution logic.

Pagination is handled explicitly by the client.

## Design Requirements

Reuse the existing ArenaHub visual identity, including
orange and black colors, typography, design tokens,
responsive layouts and facility imagery.

## Out of Scope

- Replacing the existing Django website.
- Separate authentication infrastructure.
- Cross-origin deployment.
- Global state management libraries.
- Payment processing.
- Production infrastructure migration.

## Acceptance Criteria

- Existing Django website remains functional.
- React retrieves facility data through the REST API.
- Facility filtering works without full-page reloads.
- Availability is retrieved dynamically.
- Authenticated users can create and cancel reservations.
- Server-side business rules remain authoritative.
- API errors are handled appropriately.
- Interface supports desktop and mobile layouts.
- Existing automated tests continue to pass.
- Frontend build process is documented and reproducible.

## Implementation Status

The React integration was completed during Day 6 of ArenaHub
development on December 26, 2026.

The functional acceptance criteria have been verified through
automated testing and local browser verification.

## Component Architecture

    App
    |-- FacilityExplorer
    |   |-- FacilityCard
    |   |-- FacilityDetails
    |       |-- AvailabilityPicker
    |-- BookingHistory
        |-- BookingCard

### Component Responsibilities

| Component | Responsibility |
| --- | --- |
| App | Authentication context and shared booking revision state |
| FacilityExplorer | Facility discovery, filtering and selection |
| FacilityCard | Reusable facility presentation |
| FacilityDetails | Selected facility information and availability |
| AvailabilityPicker | Date selection, time slots and reservation creation |
| BookingHistory | Personal reservation history and cancellation |
| BookingCard | Individual reservation presentation and actions |

## API Client

The reusable API client is located in:

    frontend/src/api/client.js

Its responsibilities include:

- Same-origin HTTP requests.
- JSON request and response handling.
- Session credentials.
- CSRF headers for unsafe HTTP methods.
- Structured API errors.
- Request cancellation through AbortController.
- Paginated response retrieval.
- Facility and reservation endpoint functions.

The client rejects external URLs and requests outside
the ArenaHub API namespace.

These client-side restrictions supplement server-side
security and are not an independent authorization boundary.

## State Management

React local state and hooks manage interface behaviour.

Shared reservation synchronization is implemented through
a booking revision value maintained by the App component.

After a reservation creation or cancellation attempt,
the revision value changes and triggers refreshed availability
and reservation history requests.

Existing information remains visible during background
refreshes, with explicit updating indicators.

Submission locks and disabled controls reduce duplicate
interactions while requests are pending.

The Django backend remains authoritative for reservation
availability and database integrity.

## Reservation Data Flow

    User interaction
          |
          v
    React component
          |
          v
    Reusable API client
          |
          v
    Django REST Framework
          |
          v
    Shared booking service
          |
          v
    Database

The API response updates the interface and triggers
synchronization of related reservation data.

The standard Django interface uses the same booking
service and database.

## Date and Reservation Utilities

Reusable utility functions are located in:

    frontend/src/utils/dates.js
    frontend/src/utils/bookings.js

Date utilities format and group availability using the
America/Toronto timezone.

Reservation utilities derive upcoming, in-progress,
completed and cancelled display states.

Cancellation eligibility is evaluated in the frontend
for presentation and independently enforced by the backend.

## Error Recovery and Accessibility

The implemented interface includes:

- Initial loading indicators.
- Background refresh indicators.
- Empty result states.
- Recoverable GET request failures.
- Explicit retry controls.
- Reservation success and error notifications.
- Pending request protection.
- Accessible button names and selection attributes.
- Status announcements and busy-state attributes.
- Keyboard navigation and facility detail focus management.

Failed mutation requests are not automatically retried.

These features improve accessibility but do not establish
formal WCAG compliance.

## Build and Development Workflow

Install frontend dependencies from the repository root:

    cd frontend
    npm ci

Build the frontend:

    npm run build

Generated assets are written to:

    backend/static/react/

Django loads the generated app.js and app.css files
through the explore.html template.

The generated build directory is excluded from Git.

Start Django from the backend directory:

    python manage.py runserver

Access the integrated application at:

    http://127.0.0.1:8000/explore/

Rebuild the frontend after modifying React source files.

The standalone Vite HTML entry point is informational.
The functional React application is mounted through Django.

## Verification Results

### Automated Testing

| Test category | Passed |
| --- | ---: |
| Django backend tests | 133 |
| JavaScript API client tests | 13 |
| JavaScript date utility tests | 8 |
| JavaScript reservation utility tests | 10 |
| Total | 164 |

### Final Browser Verification

| Verification category | Passed |
| --- | ---: |
| Loading, error recovery and accessibility polish | 22/22 |
| Cross-interface integration | 12/12 |
| Authentication boundaries | 12/12 |
| Responsive React interface | 18/18 |
| Responsive facility statistics correction | 6/6 |
| Total | 70/70 |

Responsive React verification was performed at viewport
widths of 1440px, 768px and 390px.

The facility statistics correction was additionally
verified at 320px.

Cross-interface testing confirmed that reservations created
or cancelled through either interface are reflected in
the other after refreshing.

## Known Limitations

- No real-time synchronization between browser tabs.
- Facility and time slot selections are not preserved
  through authentication redirects.
- No automated rendered-component or browser test suite.
- No comprehensive accessibility or cross-browser audit.
- SQLite concurrency requires further production validation.
- Generated JavaScript and CSS use predictable filenames;
  production cache invalidation requires further planning.
- Production deployment and security hardening remain
  outside the completed local integration scope.

ArenaHub remains an educational MVP and engineering
portfolio project rather than a production booking service.
