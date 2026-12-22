# CourseSeat · Workshop reservations

[English video report, 2 min 25 s](https://raw.githubusercontent.com/ArseniiAntonian/cloud-labs/main/05-design/CourseSeat.mp4) · [Transcript](transcript.md)

## The invariant

A workshop must never have more active bookings than seats. The catalog can show stale availability. Only the Booking service can confirm a seat.

![Two students request one seat](1.png)

| User action | Owner | Interface | Source of truth |
| --- | --- | --- | --- |
| Sign in | Campus identity provider | Gateway validates the campus token | Identity directory |
| Find a workshop | Catalog | GET /workshops | Catalog database and a read cache |
| Reserve a seat | Booking | POST /bookings with Idempotency-Key | Booking database |
| Cancel a reservation | Booking | DELETE /bookings/{id} | Booking database |
| Receive a receipt | Notifications | BookingConfirmed or BookingCancelled | Delivery records keyed by event ID |

![Service boundaries and flow of events](2.png)

## Contention and failure modes

The authenticated student and request key identify a single attempt. A unique constraint serializes duplicate keys. Store a hash of the request and its response so the same key cannot silently change the request. Within the transaction, issue the following update.

```sql
UPDATE inventory SET available = available - 1
WHERE workshop_id = $1 AND available > 0
RETURNING workshop_id;
```

If no row is returned for an existing workshop, persist a conflict response. Otherwise, insert the booking and outbox event and persist the success response before committing. A unique partial index on active (student, workshop) pairs prevents duplicate active reservations. If that constraint fails, roll back the decrement. Cancellation changes an active booking to cancelled and restores one seat in the same transaction. Repeating a cancellation restores no additional seats.

![Two competing reservations](3.png)

The transactional outbox avoids a gap between the database commit and message publication. The relay waits for publisher confirmation before marking an event as sent. Delivery is at least once. The worker passes the event ID to a provider supporting idempotency, records success and then acknowledges. Provider deduplication must cover the replay window. Inspect the delivery record before manually replaying older events.

![Retry and dead letter path](4.png)

## Sizing assumptions

These numbers are design estimates. Mean requests per second equal daily volume divided by 86,400. Peak is 20 times the unrounded mean. The traffic example covers reads and reservation attempts. Cancellations require additional capacity if significant.

![Daily traffic and peak estimates](5.png)

At 60,000 confirmed bookings per day the relay sees 0.69 events per second on average and about 13.9 at peak. A 30-minute broker outage at peak produces about 25,000 queued events, or 15 MB of raw payloads. At 50 deliveries per second with 13.9 new events per second, the backlog drains in about 12 minutes.

![Storage and recovery test](6.png)

Scale stateless services on request latency and workers on queue age. For a popular workshop, lock contention on the inventory row can dominate even at low aggregate load. Track lock waits, conflicts, outbox age and dead letters. Test a race for a single seat and interrupt the relay after publication but before marking the event sent. Expect one confirmed reservation, a nonnegative seat count and a single delivered receipt.
