# ArenaHub — Improvement Backlog

## Purpose

This document tracks potential enhancements, usability improvements, and technical considerations identified during development.

Items are intentionally deferred when they are not required for the current MVP milestone.

## 1. User Experience and Design

| ID | Enhancement | Priority | Status |
|---|---|---|---|
| UX-001 | Display reserved time slots as disabled or greyed-out cards instead of removing them from the schedule. | Medium | Deferred |
| UX-002 | Preserve chronological schedule positions when reservations are created or cancelled. | Medium | Deferred |
| UX-003 | Display explicit success notifications after reservation creation and cancellation. | High | Planned |
| UX-004 | Redirect users to My Bookings after successful reservation creation. | High | Planned |
| UX-005 | Conduct a cohesive visual review of all pages, including typography, spacing, responsiveness and interaction states. | Medium | Planned |
| UX-006 | Conduct a more comprehensive accessibility review, including keyboard navigation, contrast and screen reader behaviour. | Medium | Planned |

### Schedule Availability Enhancement

The current implementation displays only available time slots. Confirmed reservations are excluded through database-level filtering.

A future enhancement should:

- Display all active, upcoming time slots in chronological order.
- Visually distinguish available and unavailable time slots.
- Prevent interaction with unavailable time slots.
- Preserve reservation privacy by not exposing booking owners.
- Maintain existing server-side validation and database constraints.
- Restore availability when an eligible reservation is cancelled.

## 2. Technical Improvements

| ID | Enhancement | Priority | Status |
|---|---|---|---|
| TECH-001 | Evaluate PostgreSQL for production-grade concurrency and row-level locking. | High | Deferred |
| TECH-002 | Handle concurrent database writes and temporary database-lock errors gracefully. | High | Deferred |
| TECH-003 | Add concurrent reservation transaction tests. | High | Deferred |
| TECH-004 | Evaluate self-hosted fonts and document font licensing. | Low | Deferred |
| TECH-005 | Review static asset handling for production deployment. | Medium | Planned |

## 3. Backlog Management

Review this document at the end of each development milestone.

Priorities and implementation decisions may change as the application evolves.

Security, data integrity and core functionality take precedence over cosmetic enhancements.

## Additional Improvements Identified During Day 4

### UX-007 — In-progress reservation status

- Priority: Low
- Status: Deferred
- Display a distinct "In Progress" status for reservations
  that have started but have not yet ended.
- Currently, these reservations remain in the Upcoming /
  Active category and cannot be cancelled.

### UX-008 — Custom cancellation confirmation dialog

- Priority: Low
- Status: Deferred
- Replace the native browser confirmation dialog with an
  accessible, application-styled confirmation modal.
- Preserve server-side validation and CSRF protection.