# Worked example · Inventory reservation

This fictional scenario demonstrates how to write a complete decision without access to earlier conversations.

## Product outcome

A warehouse customer retries a reservation after a timeout. The same request should return the original reservation without consuming more stock. Reusing the request ID for a different quantity produces a conflict. The caller chooses a new ID for a new reservation.

## Technical decision

The proposed service stores a request key scoped to the customer, a request fingerprint and the result in the same transaction as the stock change. A unique constraint serializes competing claims on the same key. On retry the service compares the fingerprint and returns the recorded outcome or a conflict. A crash before commit leaves neither reservation nor stock change.

## Decision and index

The proposal favors durable replay because a client can lose a response after commit. An in-memory cache would lose the result on restart. Retention time remains open and must be agreed before promising a replay window.

| Decision | Illustrative entry | Representative test |
| --- | --- | --- |
| One stock change per accepted request key | `ReservationService.reserve` | `retryAfterLostResponse` |

## Acceptance and evidence

Start with five units. Reserve two, lose the response, then retry with the same key. The caller gets the same reservation ID and three units remain. Retry with quantity three and expect a conflict with no stock change. These cases are proposed and have not been executed.
