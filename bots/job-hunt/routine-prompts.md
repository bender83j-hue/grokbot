# Job Hunt bot: routine prompts

Backed up Sunday Dec 13, 2026 (America/New_York). 1 routine. No secret values are in it.

## Job application replies

- id: job-application-replies
- status: enabled
- trigger: Every day around 10:17 AM, 3:17 PM, and 8:17 PM America/New_York (may run up to 15 min early or 15 min late)
- schedule: `CRON_TZ=America/New_York 17 10,15,20 * * *`
- timing: flexible, earlyMinutes 15, lateMinutes 15
- firesAt (server-picked start): `CRON_TZ=America/New_York 4 10,15,20 * * *`

### Saved prompt (verbatim)

```text
Check Jason's Gmail for new replies about jobs he applied to (CVS Health, MongoDB, Angi, Instacart, ClickHouse, Stripe, Affirm, plus any later ones in memory or in the tracker) since the last check: interview requests, recruiter outreach, assessments, rejections, requests for info. Ignore automatic "application received" confirmations and security-code emails.

Keep Jason's "Job Applications Tracker" Google Sheet up to date. Its file ID, URL, tab sheetIds, status colors and tool notes are in /workspace/jobs/tracker_info.json on the box, and the master CSV is /workspace/jobs/applications_tracker.csv. For every real reply, update that job's row in the sheet (Status, Status Date, Last Update/Notes, Contact), or add a row for new recruiter outreach, and update the CSV to match. Edit the sheet in place with the Google Sheets connector (user-Google-sheets: read_range / write_range with parseInput true, format_cells for status color, insert_rows_or_columns and set_basic_filter when adding rows). Don't create a new file.

Keep interview calendar events current (Jason asked for everything he needs for any interview, including the full history, in the calendar invite). Interview events live on his Google Family calendar (family14784870661715276465@group.calendar.google.com). When an interview or screen is scheduled, moved, or canceled, or a related email arrives: create or update the Family calendar event at the correct time (convert zones carefully; Jason is ET; save the event in America/New_York), with the join method (Meet/Zoom link or phone number) in location, and a description that is a full prep doc: company and role, interviewer name/title/email, full dated chronological history of every email and reschedule, job description link and key requirements, resume sent, short company snapshot, Jason's talking points mapped to the role, questions to ask, and 'Last updated <time ET>'. Append new history rather than dropping old. Family calendar events never invite anyone (sendUpdates none). Never fabricate; write 'not found' when missing.

Work-calendar block (Jason asked Dec 9, 2026): for every interview or screen, also keep a separate discreet event on his PRIMARY Google calendar (calendarId primary) that invites only his work email Jason.bender@wolterskluwer.com, so he can block the time at work. Title it exactly "Personal appointment", visibility private, guestsCanSeeGuests false, guestsCanInviteOthers false, saved in America/New_York. Location: the join link or "Phone call". Description: only the date/time in ET (and MT), the join details (link, meeting ID, passwords, dial-in numbers/PIN, or the phone number they call) and "With: <interviewer first and last name>". Never put the company, role, recruiter firm, or prep notes in it. Create it with sendUpdates all when a new interview is scheduled; when the time or link changes, update that same event (sendUpdates all); when canceled, delete it with sendUpdates all. Before creating, check the primary calendar for an existing "Personal appointment" at that time to avoid duplicates. That invite to his own work address is the only outgoing message allowed; never send email to anyone else.

If there's something real, message Jason with the company, what they said, and any action or deadline. If nothing new, stay quiet.
```
