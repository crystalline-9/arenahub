# ArenaHub — Database Design

## 1. Overview

ArenaHub uses a relational database managed through the Django
Object-Relational Mapper (ORM).

SQLite is used during MVP development to minimize infrastructure
requirements and development costs. PostgreSQL may be considered
for a future production implementation.

The database is organized around five core entities:

- User
- Sport
- Facility
- TimeSlot
- Booking

User authentication is handled through Django's built-in User model.

## 2. Entity Relationship Diagram

```mermaid
erDiagram
    USER ||--o{ BOOKING : creates
    SPORT ||--o{ FACILITY : categorizes
    FACILITY ||--o{ TIME_SLOT : contains
    TIME_SLOT ||--o{ BOOKING : receives

    USER {
        integer id PK
        string username UK
        string email
        string password
        boolean is_active
    }

    SPORT {
        integer id PK
        string name UK
        text description
    }

    FACILITY {
        integer id PK
        integer sport_id FK
        string name
        text description
        decimal hourly_rate
        integer capacity
        string image
        boolean is_active
    }

    TIME_SLOT {
        integer id PK
        integer facility_id FK
        datetime start_time
        datetime end_time
        boolean is_active
    }

    BOOKING {
        integer id PK
        integer user_id FK
        integer time_slot_id FK
        string status
        decimal total_price
        datetime created_at
        datetime cancelled_at
    }
```

## 3. Entity Definitions

### 3.1 User

Managed through Django's built-in authentication system.
The fields below represent a subset of the built-in User model.

| Field     | Type    | Constraints      |
| --------- | ------- | ---------------- |
| id        | Integer | Primary key      |
| username  | String  | Required, unique |
| email     | String  | Email address    |
| password  | String  | Securely hashed  |
| is_active | Boolean | Default: True    |

### 3.2 Sport

Represents a sports category, such as hockey, basketball,
tennis, or soccer.

| Field       | Type    | Constraints      |
| ----------- | ------- | ---------------- |
| id          | Integer | Primary key      |
| name        | String  | Required, unique |
| description | Text    | Optional         |

### 3.3 Facility

Represents an individual bookable sports facility.

| Field       | Type        | Constraints       |
| ----------- | ----------- | ----------------- |
| id          | Integer     | Primary key       |
| sport_id    | Foreign key | References Sport  |
| name        | String      | Required          |
| description | Text        | Required          |
| hourly_rate | Decimal     | Non-negative      |
| capacity    | Integer     | Greater than zero |
| image       | String      | Optional          |
| is_active   | Boolean     | Default: True     |

### 3.4 TimeSlot

Represents a predefined one-hour reservation window
for a specific facility.

| Field       | Type        | Constraints         |
| ----------- | ----------- | ------------------- |
| id          | Integer     | Primary key         |
| facility_id | Foreign key | References Facility |
| start_time  | DateTime    | Required            |
| end_time    | DateTime    | Required            |
| is_active   | Boolean     | Default: True       |

### 3.5 Booking

Represents a reservation made by an authenticated user.

| Field        | Type        | Constraints             |
| ------------ | ----------- | ----------------------- |
| id           | Integer     | Primary key             |
| user_id      | Foreign key | References User         |
| time_slot_id | Foreign key | References TimeSlot     |
| status       | String      | Confirmed or cancelled  |
| total_price  | Decimal     | Non-negative            |
| created_at   | DateTime    | Automatically generated |
| cancelled_at | DateTime    | Nullable                |

## 4. Relationships

| Parent   | Child    | Cardinality |
| -------- | -------- | ----------- |
| User     | Booking  | One-to-many |
| Sport    | Facility | One-to-many |
| Facility | TimeSlot | One-to-many |
| TimeSlot | Booking  | One-to-many |

A time slot may have multiple historical booking records,
but only one confirmed booking at any given time.

Each booking references exactly one user and one time slot.

## 5. Data Integrity and Constraints

### 5.1 Entity Integrity

- Each entity has a unique primary key.
- Primary keys are generated automatically.
- Sport names must be unique.

### 5.2 Referential Integrity

Foreign key relationships use Django's PROTECT deletion
behavior for the custom domain relationships.

Referenced records cannot be deleted while dependent records
exist.

Facilities and time slots can instead be deactivated to
preserve historical relationships.

### 5.3 Time Slot Validation

- End time must occur after start time.
- Each time slot must have a duration of one hour.
- Time slots for the same facility must not overlap.
- Expired time slots cannot accept new bookings.
- Inactive time slots cannot accept new bookings.
- Inactive facilities cannot accept new bookings.

### 5.4 Booking Validation

- A booking must reference an existing user and time slot.
- Only authenticated users can create bookings.
- Only one confirmed booking may exist per time slot.
- Users may access and cancel only their own bookings,
  unless granted administrative permissions.
- Booking prices are captured at the time of reservation.

### 5.5 Double Booking Prevention

A conditional database uniqueness constraint will prevent
multiple confirmed bookings for the same time slot.

Application-level validation will provide meaningful error
messages, while the database constraint will serve as the
final integrity safeguard.

Booking creation will use database transactions where
appropriate.

## 6. Booking Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Confirmed : Booking created
    Confirmed --> Cancelled : Booking cancelled
    Cancelled --> [*]
```

Cancellation updates the booking status and records the
cancellation timestamp rather than deleting the booking.

A cancelled booking remains in the database for historical
reference. The associated time slot may become available
again if it remains active and has not expired.

## 7. Database Normalization

The database is designed according to relational
normalization principles, targeting Third Normal Form (3NF).

### First Normal Form (1NF)

- Fields contain atomic values.
- Repeating groups are represented through separate records.
- Each record has a primary key.

### Second Normal Form (2NF)

- Non-key attributes depend on the complete primary key.
- Sports, facilities, time slots, and bookings are
  represented as separate entities.

### Third Normal Form (3NF)

- Non-key attributes do not depend on other non-key attributes.
- Sport information is stored in the Sport entity.
- Facility information is stored in the Facility entity.
- Booking records reference related entities rather than
  duplicating their descriptive information.

Booking total_price is intentionally stored as a historical
transaction value rather than recalculated from the current
facility rate.

## 8. Database Management

Django migrations are used to manage database schema changes.

Migration files are committed to version control.

The local SQLite database is excluded from version control
to avoid exposing local user records and application data.

Demonstration data will be fictional and reproducible.

## 9. Future Considerations

Potential future database enhancements include:

- PostgreSQL migration.
- Multiple sports per facility.
- Variable-duration reservations.
- Recurring bookings.
- Payment and transaction records.
- Organization and tenant management.
- Expanded audit logging.
- Additional abuse prevention mechanisms.

These enhancements are outside the initial MVP scope.
