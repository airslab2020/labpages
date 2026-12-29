# Office calendar

Only `Fei Wang · Office Schedule` is published. Maintain events in that calendar
in Apple Calendar or iCloud. Do not put private information in this public calendar.
Titles beginning with `Office Hours` or `可预约` indicate possible meeting times;
overlapping busy events disable booking requests. Empty time is not availability.
Requests are confirmed manually by email or WeChat.

Usual meeting hours are 10:00–21:00 Beijing time, subject to confirmation.
The October 20 TMC response and October 23–25 Shenzhen conference are website
announcements in `assets/js/calendar.js`, merged with the iCloud snapshot. They
are not written back to iCloud and are not overwritten by synchronization.

The website publishes titles and Beijing times only. Private/confidential events
are labeled Busy. Notes, locations and attendees are never exported to the site.
The underlying iCloud feed is public: do not add sensitive details to it.

Recurring website schedules are defined in `tools/calendar-supplement.ics` and
merged with iCloud events during each sync. These entries are not written back to
Apple Calendar. Recurrences are expanded into the moving published date range.

Thesis progress checks (研三毕业进度检查) run on Mondays 19:00–20:00 Beijing
time from January 4 through March 15, 2027, inclusive. February 8 is skipped
for the Spring Festival holiday, leaving ten sessions.

The October 29, 2026 research meeting is replaced
by IMWUT paper revision from 14:00–20:00 Beijing time. The November 5 research
meeting remains 16:00–18:00.

Spring 2027 starts on Monday, February 22. Virtual Reality Technology runs
Mondays 14:00–18:00 in room 3-6007 in weeks 1–10. Professional English Practice
runs Wednesdays 10:00–12:00 in room 4-2216 in weeks 1–8.
Advanced Computer Networks runs Saturdays 10:00–12:00 and 14:00–16:00 in
weeks 1, 2, 7 and 8 only. All three courses are busy periods in Beijing time.

Install `tools/calendar-requirements.txt`, then run `python tools/sync-calendar.py`.
The script expands recurring events from 60 days ago to 366 days ahead. Failed
fetches do not replace the existing snapshot. A snapshot older than six hours
displays a warning.

Deployment: in GitHub Settings > Pages choose **GitHub Actions** as the source.
The Website and office calendar workflow deploys on pushes and approximately
every 30 minutes. GitHub scheduled runs may be delayed. A failed synchronization
fails deployment and preserves the last live site. No commit is made by sync.

FullCalendar 6.1.19 is vendored from the official fullcalendar npm package;
its MIT license is in assets/vendor/fullcalendar/LICENSE.md.
