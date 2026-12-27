# ArenaHub — Improvement Backlog

## Purpose

This document tracks potential enhancements, usability improvements, and technical considerations identified during development.

Items are intentionally deferred when they are not required for the current MVP milestone.

## 1. User Experience and Design

| ID | Enhancement | Priority | Status |
|---|---|---|---|
| UX-001 | Display reserved time slots as disabled or greyed-out cards instead of removing them from the schedule. | High | Planned - Day 7 |
| UX-002 | Preserve chronological schedule positions when reservations are created or cancelled. | High | Planned - Day 7 |
| UX-003 | Display explicit success notifications after reservation creation and cancellation. | High | Completed |
| UX-004 | Redirect Django users to My Bookings after successful reservation creation. | High | Completed |
| UX-005 | Conduct a cohesive visual review of all pages, including typography, spacing, responsiveness and interaction states. | Medium | Planned - Day 7 |
| UX-006 | Conduct a more comprehensive accessibility review, including keyboard navigation, contrast and screen reader behaviour. | Medium | Partially completed |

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
- Status: Completed in React; Django presentation pending.
- React distinguishes upcoming and in-progress reservations.
- The standard Django dashboard retains its existing active
  reservation presentation.
- Server-side rules prevent cancellation after a reservation starts.

### UX-008 — Custom cancellation confirmation dialog

- Priority: Low
- Status: Deferred
- Replace the native browser confirmation dialog with an
  accessible, application-styled confirmation modal.
- Preserve server-side validation and CSRF protection.

## Additional Improvements Identified During Day 6

### UX-009 - Realistic fictional facility descriptions

- Priority: High
- Status: Planned - Day 7
- Replace generic descriptions with individualized facility content.
- Update the demo seed command and existing fictional demo records.
- Maintain consistent descriptions across Django and React.
- Retain the project's fictional facility disclosure.

### UX-010 - Cross-tab reservation synchronization

- Priority: Low
- Status: Deferred
- Evaluate synchronization between independent browser tabs.
- Current React synchronization operates within the mounted application.

### TECH-006 - Automated React component and browser testing

- Priority: Medium
- Status: Deferred
- Extend existing API client and utility tests with rendered-component
  and browser-based integration tests.

### TECH-007 - Production frontend cache invalidation

- Priority: Medium
- Status: Deferred
- Evaluate hashed asset filenames and manifest-based asset resolution.

## Day 6 Backlog Review

The core React integration is complete and locally verified.

The Day 7 schedule enhancement must preserve reservation privacy,
server-side validation and database integrity across both interfaces.

Any changes to availability response semantics must be reflected
in the API documentation and regression tests.

Production infrastructure, concurrency validation and comprehensive
accessibility testing remain outstanding.
