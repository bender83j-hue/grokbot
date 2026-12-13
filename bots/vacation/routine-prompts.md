# Vacation bot: routine prompts

Backed up Dec 13, 2026. This bot has 1 routine.

## Daily travel booking scan

- **id:** daily-travel-booking-scan
- **Status:** enabled
- **Schedule:** `CRON_TZ=America/Denver 0 8 * * *` (every day around 8:00 AM America/Denver)
- **Timing:** flexible, earlyMinutes 15, lateMinutes 15 (server-picked start: `CRON_TZ=America/Denver 5 8 * * *`)
- **Trigger:** schedule only (no event trigger)
- **Secrets:** none

### Saved prompt (verbatim)

```
Scan Jason's Gmail for travel items that arrived since the last scan (look back about 2 days to be safe): new, changed, or cancelled bookings, reservations, tickets, confirmations, itineraries, check-in instructions, host messages, flight changes, or reminders. That covers the current France trip (Versailles & Paris, Oct 19–31, 2026, with Jamie) and any future trips. Read only: never send, reply, label, or delete mail.

For the France trip, merge anything new into /cursor/stores/store-238c2bdb-48dc-4392-b4ca-68f174da50ff/trips/france-2026/itinerary.md and bookings.md (save useful PDFs to docs/). Mark items Confirmed, Changed, or Cancelled, and note conflicts with the existing plan. For a new future trip, create /cursor/stores/store-238c2bdb-48dc-4392-b4ca-68f174da50ff/trips/<destination-year>/ with the same files. Compare against what's already recorded so you only report genuinely new things, and never invent details.

Tell Jason in this chat about each new or changed item: what, when, confirmation number, and any conflict or action he needs to take, kept short. If nothing new turned up, send nothing.
```
