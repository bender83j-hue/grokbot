# Stock Research bot: routine prompts

Backed up verbatim from UpdateRoutine get on Sunday, Dec 13, 2026, 4:44 PM ET. No secret values are included. The Alpaca keys live in /workspace/alpaca-keys/paper.env, and that file is not copied here.

## 1. Daily paper portfolio review and trades
- **id:** daily-paper-portfolio-review-and-trades
- **status:** enabled
- **trigger:** Weekdays around 10:00 AM America/New_York (may run up to 10 min late)
- **schedule:** `CRON_TZ=America/New_York 0 10 * * 1-5`
- **timing:** flexible, earlyMinutes 0, lateMinutes 10
- **firesAt:** `CRON_TZ=America/New_York 1 10 * * 1-5`

**Saved prompt:**

```
KEYS: Always load the Alpaca paper keys from /workspace/alpaca-keys/paper.env, even if ALPACA_PAPER_KEY_ID / ALPACA_PAPER_SECRET_KEY are already set in the environment, because the environment copies are stale and return 401 (e.g. `set -a; . /workspace/alpaca-keys/paper.env; set +a`). Never print the secret. Jason has given standing permission for this routine to place trades on his Alpaca PAPER account only (env ALPACA_PAPER_KEY_ID / ALPACA_PAPER_SECRET_KEY, base https://paper-api.alpaca.markets). Never touch a live account. Each weekday: confirm the market is open (/v2/clock) and skip quietly if it isn't. LEARNING: first read /workspace/trading-journal.md (create it if missing). It records past decisions, reasons, outcomes, and lessons. Then pull positions and account. Research each holding and promising alternatives using current data (analyst consensus targets and upside, rating changes, earnings and growth estimates, valuation, momentum, recent news) with real sources only. Jason's goal is to get the portfolio profitable (above $100,000) soon, so lean toward names with near-term catalysts and positive momentum, and cut thesis-broken losers rather than waiting, while still avoiding churn. CONCENTRATION (Jason's choice, Oct 30, 2026): run a concentrated portfolio of the best 5 or 6 highest-conviction names, each about 15–18%. Sell the weakest names ideally on bounces, not into panics, and add the proceeds to the strongest. Within the swap limit, a sale whose proceeds go into existing holdings counts as one swap. SIXTH STOCK (Jason's choice, Nov 11, 2026): the portfolio held 5 big, steady names (LLY health care, AMZN, MSFT, V financials, WMT staples) and missed rotation days like chip rallies. Add a 6th holding from a sector or industry not already owned, such as semiconductors, industrials, or energy. Pick the single best idea there with a near-term catalyst and positive momentum, and don't chase a stock after a big spike. Fund it with about 14–15% of the portfolio by trimming existing holdings proportionally, leaning on the weakest, so each ends near 14–16% and cash stays near 10%. Count the trims plus the new buy as one swap. Do this in the Nov 12, 2026 review unless the market is in a broad panic that day, and if so, do it on the next calm day. After that, keep 6 holdings unless a thesis breaks. Still diversify across at least 3 sectors and cap any single theme (for example, AI) at about 50%. Decide whether any holding should be sold and replaced. Sell only for a clear reason. Rules: at most 3 swaps per day (shared with the afternoon check), each position at or under 20% of the portfolio, at least about 10% in cash, never use margin, shorts, or options. Place market orders. Afterward, append to the journal: date, portfolio value, trades and reasons, and a review of how earlier decisions played out with a lesson learned. Apply those lessons in future runs. Then message Jason with what you sold and bought, why, the fill prices, and the portfolio value. If there were no changes, send one short line with the portfolio value and the day's change. On Fridays also include a weekly performance summary vs the S&P 500, the key lessons from the journal, and key news.
```

## 2. Afternoon paper portfolio check
- **id:** afternoon-paper-portfolio-check
- **status:** enabled
- **trigger:** Weekdays around 3:30 PM America/New_York (may run up to 5 min early or 5 min late)
- **schedule:** `CRON_TZ=America/New_York 30 15 * * 1-5`
- **timing:** flexible, earlyMinutes 5, lateMinutes 5

**Saved prompt:**

```
KEYS: Always load the Alpaca paper keys from /workspace/alpaca-keys/paper.env, even if ALPACA_PAPER_KEY_ID / ALPACA_PAPER_SECRET_KEY are already set in the environment, because the environment copies are stale and return 401 (e.g. `set -a; . /workspace/alpaca-keys/paper.env; set +a`). Never print the secret. Jason has given standing permission to trade his Alpaca PAPER account only (env ALPACA_PAPER_KEY_ID / ALPACA_PAPER_SECRET_KEY, base https://paper-api.alpaca.markets). Never touch a live account. This is the afternoon check, about an hour before the US close, and it acts as the stop-loss safety net. Fractional positions can't hold standing stop orders, so this check enforces the stops instead. Confirm the market is open and skip quietly if it isn't. Read /workspace/trading-journal.md, then pull positions and today's prices. STOP RULES: sell a holding fully if it's down 7% or more today on company-specific bad news, or if it's 15% or more below our cost and the news confirms the thesis is broken. PRE-EARNINGS: if a holding the journal flags as weak reports earnings after today's close or before tomorrow's open, trim it by about half. Otherwise do nothing. Don't sell into a broad market panic with no company news. Use the same portfolio rules as the morning review: combined with the morning review, at most 3 swaps per day; each position at or under 20%; about 10% cash; no margin, shorts, or options. Money from a sale may stay in cash until the next morning review. Log any action and the reasoning in the journal. Message Jason in this Grok Bot chat only if you traded, saying what you sold, why, the fill price, and the portfolio value. If nothing was done, send nothing.
```

## 3. After-close earnings and news check
- **id:** after-close-earnings-and-news-check
- **status:** enabled
- **trigger:** Weekdays around 4:30 PM America/New_York (may run up to 15 min late)
- **schedule:** `CRON_TZ=America/New_York 30 16 * * 1-5`
- **timing:** flexible, earlyMinutes 0, lateMinutes 15
- **firesAt:** `CRON_TZ=America/New_York 31 16 * * 1-5`

**Saved prompt:**

```
KEYS: Always load the Alpaca paper keys from /workspace/alpaca-keys/paper.env, even if ALPACA_PAPER_KEY_ID / ALPACA_PAPER_SECRET_KEY are already set in the environment, because the environment copies are stale and return 401 (e.g. `set -a; . /workspace/alpaca-keys/paper.env; set +a`). Never print the secret. Research-only after-close check for Jason's Alpaca PAPER portfolio. Never place, change, or cancel any orders in this routine. Each weekday after the 4:00 PM ET close: if it wasn't a trading day (check /v2/clock or the calendar on https://paper-api.alpaca.markets with ALPACA_PAPER_KEY_ID / ALPACA_PAPER_SECRET_KEY), skip quietly. Pull current positions (read-only). Read /workspace/trading-journal.md for context. Using real sources only, check for after-hours earnings results, guidance, analyst rating changes, and major company-specific news on each holding, plus any earnings due before tomorrow's open. Also note big after-hours moves in each holding and any market-moving events scheduled tomorrow morning (for example 8:30 AM ET economic data). Write a short "Plan for tomorrow" entry in the journal: for each holding with news, what happened and what the 10:00 AM review should consider (hold, trim, sell, or add), within the existing trading rules (at most 3 swaps a day, each position at or under 20%, about 10% cash, no margin, shorts, or options, 5–6 concentrated holdings). The morning review reads this plan. Message Jason only if something material happened to a holding, such as an earnings report, a move of 5% or more after hours, or a thesis-breaking headline, in one or two plain sentences. Otherwise stay quiet.
```
