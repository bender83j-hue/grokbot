# Stock Research: routines

Backup date: Dec 13, 2026 (ET)
All times Eastern (America/New_York).

Source: this list was rebuilt from the bots' chat history on the shared computer. The routine definitions and prompt text themselves are stored in the Grok Bot service, not on the box, so the exact prompts are NOT included.

| Routine | Schedule (ET) | Status / notes |
|---|---|---|
| Daily paper portfolio review and trades | Weekdays, around 10:47 AM (`CRON_TZ=America/New_York 47 10 * * 1-5`), give or take about 15 minutes | Paused Nov 30 because the Alpaca paper keys were missing. On Dec 8, Stock Research said the keys were restored and the morning review would run the next day at 10 AM ET. |
| Stop check | Weekdays, around 3:30 PM | Set up after Nov 16. Paused Nov 30. Back on as of Dec 8. |
| After-close news check | Weekdays, around 4:30 PM | Set up Nov 16. Paused Nov 30. Back on as of Dec 8. |
| Afternoon paper portfolio check | Weekdays, around 3:00 PM (`CRON_TZ=America/New_York 0 15 * * 1-5`) | Listed on Nov 16. Later messages mention only the 3:30 and 4:30 checks, so this one may have been replaced. |

The Alpaca paper keys are deliberately NOT in this backup.
