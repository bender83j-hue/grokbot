# Shopify bot: routine prompts

Backed up Dec 13, 2026. 2 routines. No secret values present.

## Logged Home daily order check
- id: logged-home-daily-order-check
- status: enabled
- schedule: `CRON_TZ=America/New_York 51 9 * * *` (every day around 9:51 AM America/New_York)
- timing: flexible, earlyMinutes 15, lateMinutes 15 (server-picked start: `CRON_TZ=America/New_York 40 9 * * *`)

### Saved prompt
```
Check Jason's Shopify store Logged Home (loggedhome.com) for orders from roughly the last day and for any older orders that are still open. Make sure each order is moving: paid, sent to its fulfillment source (Printify for print-on-demand, or a furniture maker once those are added), and shipped within a normal time. Flag anything unpaid, unfulfilled for more than 3 days, refunded, cancelled, disputed, or carrying a customer note that needs a reply. Don't change orders, issue refunds, or contact customers or suppliers; if a reply is needed, propose a draft for Jason to approve. Send results to Jason in this Grok Bot chat. Message him only when there are new orders worth a short summary or something needs attention; if there are no new orders and nothing needs attention, send nothing.
```

## Logged Home weekly sales summary
- id: logged-home-weekly-sales-summary
- status: enabled
- schedule: `CRON_TZ=America/New_York 51 9 * * 1` (every Monday around 9:51 AM America/New_York)
- timing: flexible, earlyMinutes 15, lateMinutes 15 (server-picked start: `CRON_TZ=America/New_York 48 9 * * 1`)

### Saved prompt
```
Put together a short weekly summary of Jason's Shopify store Logged Home (loggedhome.com) for the past 7 days (Monday through Sunday, Mountain time): total sales, order count, average order value, top-selling products, how it compares to the week before, and any products that haven't sold in a long time. Add one or two practical suggestions (for example a seasonal collection, a discount, or a product to retire), but don't change anything in the store. Send it to Jason in this Grok Bot chat every week, even if sales were zero; in that case say so in a sentence.
```
