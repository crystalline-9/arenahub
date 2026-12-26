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

The React application will be served through Django
under the same origin as the REST API.

## Proposed Entry Point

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

React source code will reside in the frontend directory.

Compiled assets will be served through Django static
files.

Source code and dependency lockfiles will be tracked
in Git. Installed dependencies and generated build
artifacts will be excluded.

## API Integration

The React interface will consume the existing REST API
documented in docs/api.md.

Facility image resolution is exposed through the API using
a shared backend utility. React consumes the resolved image
URL without duplicating image resolution logic.

Pagination must be handled explicitly by the client.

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
