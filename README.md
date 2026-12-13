# Grok Bot setup backup

Backup date: Sunday, Dec 13, 2026 (ET)
Owner: Jason Bender

This is a backup of the setup for Jason's Grok Bot bots: profiles, settings, a rebuilt list of each bot's routines, and the Wyze sprinkler controller code. Passwords, API keys, tokens, cookies, browser profiles, vault data, attachments, and chat history are deliberately left out.

| Bot | ID | Role |
|---|---|---|
| BenderBot | 24e51312-e86f-4a35-8c1d-e9b4af03c953 | Manager bot. Coordinates Jason's other bots so they work together without duplicating work, and leads the BenderBot Captain group when Jason says so. |
| Google Assistant (formerly Gmail) | 2e26b3f3-9991-4b6e-af51-ab6bb9a36909 | Gmail, Calendar, Drive and Voice: invoice/bill watch, promo cleanup, calendar sync, bill reminders, drafts Jason approves. |
| Job Hunt | 3082f91e-8915-4a11-80bb-eeea80b45e45 | Finds and applies to remote PM roles, tracks applications, and checks Gmail for job replies and interview scheduling. |
| Stock Research | 3f654f84-d542-4bd9-a8b2-72015363ee9f | Runs the Alpaca paper trading account: morning review, stop check, after-close check. |
| Shopify | 79b68e10-3905-498d-8f54-c84812a7d96f | Runs the Logged Home store: daily order check and weekly sales summary. |
| Rentals (formerly Vero) | 902bc978-81b3-41d2-88d6-d4d25206aa7a | Bender Villa (Vero Beach) and Crested Butte rentals: guest messages, occupancy to Family calendar, HomeExchange, Kayla turnover texts, payout emails. |
| Vacation | acb3a8de-398e-4dcf-a07b-8aada13099e0 | Trip logistics and a daily Gmail travel booking scan. |
| Wyze | 4e038947-d872-4676-b15a-a1d5b302bd36 | Wyze smart home devices across two homes, including a weather-aware sprinkler controller (built, not turned on). |
| BenderBot Captain (group chat) | 43d535d8-120c-4a59-b761-52dd40384c8b | Group chat. Members: Google Assistant, Stock Research, Shopify, Job Hunt, Rentals, BenderBot (see bots/benderbot-captain/group.json). |

## Layout

- `bots/<bot>/profile.json`, `settings.json`: copied as-is from the box.
- `bots/<bot>/routines.md`: each bot's routines, schedules (Eastern) and status, rebuilt from chat history.
- `bots/wyze/sprinkler-controller/`: the sprinkler controller's config and scripts.
- `skills/`: shared skills (none existed).

## What this backup does not include

- **Exact routine prompts.** Routine definitions live in the Grok Bot service, not in files on the box, and no routine files were found. `routines.md` records names, schedules and status only.
- **Bot memory and instructions.** These live in the Grok Bot account, not on the box.
- **Secrets:** passwords, API keys (including the Alpaca paper keys), tokens, cookies, browser profiles, vault data. Also left out: chat attachments, images, and workspace working files.
- **Redactions:** the street address and GPS coordinates in `bots/wyze/sprinkler-controller/config.json`.
