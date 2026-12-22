# CourseSeat · English narration

The video uses synthetic English speech.

## The last seat

Imagine two students clicking reserve for the last seat in a workshop. Both screens show one available place. How can we guarantee that only one student gets a confirmation? Course Seat is a campus booking system. Students browse workshops, reserve or cancel a seat, and receive a notification. A confirmed booking must survive even if the notification service is offline.

## Service boundaries

The gateway validates a campus login and routes requests. The catalog owns titles and schedules. A separate booking service owns capacity, reservations, and the event outbox in one database. These records must change together. The notification service keeps its own delivery history. It consumes events through a broker, so email latency never delays the booking response.

## Two requests, one winner

Each client sends a unique request key. In one transaction, the booking service checks the key and decrements capacity only if a seat remains. The first update locks the workshop row. The second waits. Once the first transaction commits a reservation and its event, the second update finds zero seats and returns a conflict. Retrying the first request with the same key returns the stored result.

## When delivery fails

The outbox relay publishes each committed event and waits for a broker confirmation. A crash before it marks the event as sent can cause a duplicate. The worker uses the event identifier as the email provider's idempotency key and records success before acknowledging the message. Transient errors trigger delayed retries. After three retries, the message goes to a dead letter queue for investigation.

## How much traffic?

Assume forty thousand daily users. Each makes twelve catalog reads and two booking attempts. That gives five hundred and sixty thousand requests per day, or about six and a half per second on average. A twenty fold peak means about one hundred and thirty requests per second. Most requests are reads, so we can cache workshop descriptions. Final availability always comes from the booking transaction.

## Storage and operations

Assume sixty thousand successful reservations per day. At five hundred bytes each, the raw records need about eleven gigabytes per year. Seven days of six hundred byte events add two hundred and fifty two megabytes. These estimates exclude indexes, backups and replicas. To test the design, race a hundred requests for one seat and then disconnect the broker. Expect one reservation and one eventual notification after recovery.
