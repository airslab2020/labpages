import importlib.util
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("sync_calendar", Path(__file__).with_name("sync-calendar.py"))
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


class CalendarTests(unittest.TestCase):
    def convert(self, events=""):
        raw = "BEGIN:VCALENDAR\r\nVERSION:2.0\r\nX-WR-CALNAME:" + sync.NAME + "\r\n" + events + "END:VCALENDAR\r\n"
        return sync.convert(raw.encode(), datetime(2026, 10, 20, tzinfo=timezone.utc))

    def test_empty(self):
        self.assertEqual(self.convert()["events"], [])

    def test_recurrence_timezone_privacy(self):
        data = self.convert("BEGIN:VEVENT\r\nUID:secret-id\r\nDTSTART:20261020T010000Z\r\nDTEND:20261020T020000Z\r\nRRULE:FREQ=DAILY;COUNT=3\r\nEXDATE:20261021T010000Z\r\nSUMMARY:Office Hours\r\nDESCRIPTION:secret note\r\nLOCATION:secret room\r\nEND:VEVENT\r\n")
        self.assertEqual(len(data["events"]), 2)
        self.assertEqual(data["events"][0]["start"], "2026-10-20T09:00:00+08:00")
        self.assertEqual(data["events"][0]["kind"], "available")
        self.assertNotIn("secret", str(data))

    def test_private_all_day(self):
        event = self.convert("BEGIN:VEVENT\r\nUID:1\r\nDTSTART;VALUE=DATE:20261020\r\nDTEND;VALUE=DATE:20261022\r\nSUMMARY:Private title\r\nCLASS:PRIVATE\r\nEND:VEVENT\r\n")["events"][0]
        self.assertEqual(event["title"], "Busy")
        self.assertTrue(event["allDay"])
        self.assertEqual(event["end"], "2026-10-22")

    def test_reject_wrong_calendar(self):
        with self.assertRaises(ValueError):
            sync.convert(b"BEGIN:VCALENDAR\r\nVERSION:2.0\r\nX-WR-CALNAME:Personal\r\nEND:VCALENDAR\r\n")

    def test_thesis_checks_on_mondays_except_spring_festival(self):
        data = sync.convert(sync.SUPPLEMENT.read_bytes(), datetime(2026, 10, 21, tzinfo=timezone.utc))
        thesis = [e for e in data["events"] if e["title"].startswith("研三")]
        dates = [
            "2027-01-04", "2027-01-11", "2027-01-18", "2027-01-25",
            "2027-02-01", "2027-02-15", "2027-02-22",
            "2027-03-01", "2027-03-08", "2027-03-15",
        ]
        self.assertEqual(
            [(e["start"], e["end"]) for e in thesis],
            [(f"{day}T19:00:00+08:00", f"{day}T20:00:00+08:00") for day in dates],
        )
        for event in thesis:
            self.assertEqual(event["title"], "研三毕业进度检查")
            self.assertEqual(event["kind"], "busy")
            self.assertFalse(event["allDay"])

    def test_november_research_meeting(self):
        data = sync.convert(sync.SUPPLEMENT.read_bytes(), datetime(2026, 10, 21, tzinfo=timezone.utc))
        meetings = [e for e in data["events"] if e["title"] == "科研组会"]
        self.assertEqual([e["start"] for e in meetings], ["2026-11-05T16:00:00+08:00"])
        self.assertTrue(all(e["end"].endswith("T18:00:00+08:00") for e in meetings))

    def test_spring_2027_teaching_schedule(self):
        data = sync.convert(sync.SUPPLEMENT.read_bytes(), datetime(2027, 2, 1, tzinfo=timezone.utc))
        week_one = date(2027, 2, 22)
        for title, weeks, weekday, slots in [
            ("虚拟现实技术（3-6007）", range(1, 11), 0, [(14, 18)]),
            ("专业英语实践（4-2216）", range(1, 9), 2, [(10, 12)]),
            ("高等计算机网络", (1, 2, 7, 8), 5, [(10, 12), (14, 16)]),
        ]:
            with self.subTest(course=title):
                expected = []
                for week in weeks:
                    day = week_one + timedelta(weeks=week - 1, days=weekday)
                    for start, end in slots:
                        expected.append((f"{day}T{start}:00:00+08:00", f"{day}T{end}:00:00+08:00"))
                classes = [e for e in data["events"] if e["title"] == title]
                self.assertEqual([(e["start"], e["end"]) for e in classes], expected)
                self.assertTrue(all(e["kind"] == "busy" and not e["allDay"] for e in classes))

    def test_october_29_replaces_research_meeting(self):
        data = sync.convert(sync.SUPPLEMENT.read_bytes(), datetime(2026, 10, 28, tzinfo=timezone.utc))
        events = [e for e in data["events"] if e["start"].startswith("2026-10-29")]
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["title"], "IMWUT论文修改")
        self.assertEqual(events[0]["start"], "2026-10-29T14:00:00+08:00")
        self.assertEqual(events[0]["end"], "2026-10-29T20:00:00+08:00")
        self.assertEqual(events[0]["kind"], "busy")


if __name__ == "__main__":
    unittest.main()
