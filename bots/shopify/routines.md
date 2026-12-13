# Shopify: routines

Backup date: Dec 13, 2026 (ET)
All times Eastern (America/New_York).

Source: this list was rebuilt from the bots' chat history on the shared computer. The routine definitions and prompt text themselves are stored in the Grok Bot service, not on the box, so the exact prompts are NOT included.

| Routine | Schedule (ET) | Status / notes |
|---|---|---|
| Logged Home daily order check | Daily, 9:51 AM (`CRON_TZ=America/New_York 51 9 * * *`), give or take about 15 minutes | Messages Jason only when there are new orders or something is stuck. On Dec 11, Shopify reported that the Dec 10 and Dec 11 runs failed because the scheduled run saw Shopify as disconnected, even though the connection was fine. |
| Logged Home weekly sales summary | Mondays, 9:51 AM (`CRON_TZ=America/New_York 51 9 * * 1`) | A short summary of the previous week, with a suggestion or two. |
