# ArenaHub — React Frontend

The ArenaHub React frontend provides an interactive sports facility
discovery and reservation experience integrated into the Django application.

## Technology Stack

- React
- JavaScript
- Vite
- Fetch API
- CSS and shared ArenaHub design tokens
- ESLint
- Node.js native test runner

## Features

- Dynamic facility discovery and sport filtering
- Interactive facility details
- Date and time slot selection
- Authenticated reservation creation
- Personal reservation history
- Reservation cancellation
- Automatic synchronization of availability and booking history
- Loading, error, empty and success states
- Responsive layouts and accessible interaction controls

## Architecture

React is embedded within the Django application at `/explore/`.

The frontend communicates with the Django REST Framework API using
same-origin HTTP requests, Django session authentication and CSRF protection.

Django remains responsible for authentication, authorization, pricing,
reservation validation and database operations.

The standard Django interface remains independently functional.

## Installation

From the repository root:

    cd frontend
    npm ci

## Build

    npm run build

Vite generates the frontend assets in:

    backend/static/react/

Generated assets and node_modules are excluded from version control.

## Run the Application

With the Python virtual environment activated, start Django from the
backend directory:

    python manage.py runserver

Open:

    http://127.0.0.1:8000/explore/

The Django backend must be configured and migrated. Demo facilities
can be populated using the documented seed command.

The standalone Vite page is informational. Django serves the actual
application, authentication context and shared styles.

## Development Workflow

After modifying React source files, rebuild the frontend:

    npm run build

Refresh the Django application in the browser.

## Testing

Run JavaScript tests:

    npm test

Run linting:

    npm run lint

The JavaScript test suite covers API communication, pagination,
CSRF handling, date formatting and reservation state utilities.

## Project Structure

    frontend/
    |-- src/
    |   |-- api/
    |   |-- components/
    |   |-- utils/
    |   |-- App.jsx
    |   |-- App.css
    |   |-- index.css
    |   |-- main.jsx
    |-- index.html
    |-- package.json
    |-- package-lock.json
    |-- vite.config.js
    |-- eslint.config.js
    |-- README.md

## Further Documentation

- [Project README](../README.md)
- [React integration](../docs/react-integration.md)
- [REST API documentation](../docs/api.md)
- [Application architecture](../docs/architecture.md)

## Limitations

ArenaHub is an educational MVP, not a production booking service.

The frontend does not currently implement real-time cross-tab
synchronization, automated rendered-component tests or a comprehensive
accessibility audit.

Production deployment and security hardening require further validation.
