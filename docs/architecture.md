# ArenaHub — Application Architecture

## 1. Architecture Overview

ArenaHub follows a modular monolithic architecture.

The application is organized into separate functional modules
within a single Django backend. Each module has clearly defined
responsibilities while sharing the same application runtime
and relational database.

The project uses a monorepo structure, containing backend,
frontend, and technical documentation within a single Git repository.

This approach prioritizes maintainability, simplicity,
development efficiency, and separation of concerns.

## 2. Technology Stack

| Technology            | Purpose                             |
| --------------------- | ----------------------------------- |
| Python                | Backend programming language        |
| Django                | Backend web framework               |
| Django REST Framework | REST API development                |
| SQLite                | Relational database                 |
| Django ORM            | Database abstraction and queries    |
| Django Templates      | Server-rendered frontend            |
| HTML                  | Page structure                      |
| CSS                   | Styling and responsive design       |
| JavaScript            | Client-side interactivity           |
| React                 | Secondary API-driven frontend       |
| Vite                  | React development and build tooling |
| python-dotenv         | Local environment configuration     |
| Git                   | Version control                     |
| GitHub                | Source code hosting                 |
| Mermaid               | Technical diagrams                  |

## 3. System Architecture

```mermaid
flowchart TD
    U[User Browser]
    T[Django Templates]
    R[React Frontend]
    A[Django Admin]
    V[Django Views]
    API[Django REST Framework]
    S[Business Logic and Services]
    ORM[Django ORM and Models]
    DB[(SQLite Database)]

    U --> T
    U --> R
    U --> A

    T <-->|HTTP Requests and HTML| V
    R <-->|HTTP Requests and JSON| API

    V --> S
    API --> S

    V --> ORM
    API --> ORM
    S --> ORM
    A --> ORM

    ORM <--> DB
```

The Django backend acts as the central application layer.

Both the server-rendered interface and the React interface
access the same underlying database and business functionality.

## 4. Repository Structure

The following represents the intended MVP repository structure.
Additional files and directories will be introduced as development
progresses.

```text
arenahub/
├── backend/
│   ├── accounts/
│   ├── bookings/
│   ├── config/
│   ├── facilities/
│   ├── templates/
│   ├── static/
│   ├── .env.example
│   ├── manage.py
│   └── requirements.txt
├── frontend/
├── docs/
│   ├── requirements.md
│   ├── database.md
│   ├── architecture.md
│   ├── api.md
│   └── screenshots/
├── .gitignore
├── LICENSE
└── README.md
```

Local environment files, virtual environments, generated
dependencies, and local database files are excluded from
version control.

## 5. Backend Application Modules

### 5.1 Config

Responsible for project-level configuration.

Responsibilities:

- Django application settings.
- Environment variable configuration.
- Root URL routing.
- WSGI and ASGI entry points.
- Installed application configuration.

### 5.2 Accounts

Responsible for user-facing authentication functionality.

Responsibilities:

- User registration.
- User login and logout.
- Authentication-related forms and views.
- Account-related URL routing.

The application uses Django's built-in User model rather than
introducing a custom authentication model for the MVP.

### 5.3 Facilities

Responsible for sports facilities and their availability.

Responsibilities:

- Sport categories.
- Facility records.
- Facility directory and filtering.
- Facility detail views.
- Time slot management.
- Availability queries.
- Facility-related API endpoints.
- Administrative configuration.

Core models:

- Sport
- Facility
- TimeSlot

### 5.4 Bookings

Responsible for reservation management.

Responsibilities:

- Booking creation.
- Booking cancellation.
- User booking history.
- Reservation validation.
- Double booking prevention.
- Booking price calculation.
- Booking-related API endpoints.
- Administrative configuration.

Core model:

- Booking

## 6. Application-Level Separation of Concerns

Individual Django applications may contain the following
components as required:

| Component      | Responsibility                         |
| -------------- | -------------------------------------- |
| models.py      | Database entities and relationships    |
| views.py       | Server-rendered request handling       |
| urls.py        | Application URL routing                |
| forms.py       | HTML form processing and validation    |
| serializers.py | API data representation and validation |
| api_views.py   | REST API request handling              |
| services.py    | Shared business operations             |
| admin.py       | Administrative interface configuration |
| tests.py       | Automated application tests            |
| migrations/    | Database schema change instructions    |

Not every application requires every component.

Files will be introduced when their functionality is needed
rather than created prematurely.

## 7. Django MVT Architecture

ArenaHub follows Django's Model-View-Template architecture
for its server-rendered interface.

- Model: Defines database entities, relationships, and constraints.
- View: Processes HTTP requests and coordinates application logic.
- Template: Presents application data through rendered HTML.

```mermaid
sequenceDiagram
    participant B as Browser
    participant U as URL Router
    participant V as Django View
    participant M as Model and ORM
    participant D as Database
    participant T as Template

    B->>U: HTTP Request
    U->>V: Route Request
    V->>M: Query Data
    M->>D: Database Query
    D-->>M: Query Results
    M-->>V: Model Objects
    V->>T: Render Context
    T-->>V: Rendered HTML
    V-->>B: HTTP Response
```

## 8. REST API Architecture

Django REST Framework provides a programmatic interface
to core application functionality.

The API will support:

- Facility discovery.
- Facility details.
- Availability queries.
- Booking creation.
- User booking history.
- Booking cancellation.

API endpoints will use appropriate HTTP methods, status codes,
authentication, permissions, and validation.

Serializers will transform model data into API representations
and validate incoming request data.

```mermaid
sequenceDiagram
    participant C as API Client
    participant U as URL Router
    participant V as API View
    participant S as Serializer
    participant L as Business Logic
    participant D as ORM and Database

    C->>U: HTTP Request
    U->>V: Route Request
    V->>V: Authentication and Permissions
    V->>S: Validate Request Data
    S-->>V: Validated Data
    V->>L: Execute Operation
    L->>D: Database Operation
    D-->>L: Result
    L-->>V: Operation Result
    V->>S: Serialize Response Data
    S-->>V: Serialized Data
    V-->>C: JSON Response
```

Detailed endpoint specifications will be documented separately
in docs/api.md.

## 9. Business Logic and Service Layer

Shared business operations will be separated from individual
HTML views and REST API views where appropriate.

The booking service layer will centralize operations such as:

- Checking facility and time slot availability.
- Validating reservation eligibility.
- Calculating booking prices.
- Creating reservations.
- Cancelling reservations.
- Managing database transactions.

Both HTML views and API views will use these shared operations.

```mermaid
flowchart TD
    H[HTML Booking View]
    A[REST API Booking View]
    S[Booking Service]
    V[Business Validation]
    M[Booking Model and ORM]
    D[(Database Constraints)]

    H --> S
    A --> S
    S --> V
    V --> M
    M --> D
```

This approach reduces duplicated business logic and promotes
consistent behavior across application interfaces.

Database constraints provide an additional integrity safeguard
independent of the request interface.

Administrative write operations must also preserve the
applicable business rules and database constraints.

## 10. Frontend Architecture

### 10.1 Django Templates

Django templates serve as the primary frontend for the MVP.

Responsibilities:

- Homepage.
- Facility directory.
- Facility detail pages.
- Authentication pages.
- Reservation forms.
- User booking history.
- Responsive presentation.

### 10.2 React

A lightweight React frontend will demonstrate consumption
of the Django REST API.

Its scope will be intentionally limited to fit the MVP
development schedule.

React will communicate with the backend through HTTP requests
rather than accessing the database directly.

The React interface will not duplicate backend business logic.

## 11. Security and Configuration

The MVP will implement foundational security practices:

- Environment-based secret configuration.
- Django authentication and password hashing.
- Session management.
- CSRF protection where applicable.
- Server-side input validation.
- API authentication and permissions.
- Booking ownership verification.
- Database integrity constraints.
- Basic API request throttling.
- Exclusion of sensitive local files from version control.

The application will not be represented as production-ready.

Additional security assessment and infrastructure hardening
would be required before commercial deployment.

## 12. Testing Strategy

Automated tests will focus on critical application behavior.

Testing priorities include:

- Model creation and relationships.
- Database constraints.
- Time slot validation.
- Booking creation and cancellation.
- Double booking prevention.
- Authentication and authorization.
- Booking ownership restrictions.
- API responses and validation.

Django TestCase and Django REST Framework APITestCase
will be used where appropriate.

## 13. Architectural Decisions

| Decision                   | Rationale                                                                        |
| -------------------------- | -------------------------------------------------------------------------------- |
| Modular monolith           | Reduces infrastructure complexity while maintaining separation of concerns.      |
| Monorepo                   | Simplifies version control and coordination between application components.      |
| Django                     | Provides integrated ORM, authentication, routing, templates, and administration. |
| SQLite                     | Enables local development without additional database infrastructure.            |
| Django REST Framework      | Provides structured API development tools.                                       |
| Built-in User model        | Avoids unnecessary authentication complexity for the MVP.                        |
| Shared booking services    | Promotes consistent business logic across interfaces.                            |
| Django Templates           | Enables a functional frontend without requiring a separate client application.   |
| Lightweight React frontend | Demonstrates API consumption and frontend integration.                           |
| Status-based cancellation  | Preserves historical booking records.                                            |
| Environment variables      | Separates sensitive configuration from source code.                              |

## 14. Future Architectural Considerations

Potential future enhancements include:

- PostgreSQL database infrastructure.
- Production deployment configuration.
- Background task processing.
- Caching.
- Advanced monitoring and logging.
- Expanded security and abuse prevention.
- Multi-organization support.
- Payment service integration.
- Continuous integration and deployment.

These enhancements will be evaluated against actual application
requirements rather than introduced prematurely.

ArenaHub prioritizes a functional, understandable, and
maintainable MVP over unnecessary architectural complexity.
