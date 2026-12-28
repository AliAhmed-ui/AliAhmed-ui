import unittest
from datetime import date, timedelta
from xml.etree import ElementTree as ET

from render_calendar import render


def sample(start=date(2025, 12, 28), length=366):
    days = []
    weeks = []
    for n in range(length):
        day = start + timedelta(days=n)
        if n == 0 or day.weekday() == 6:
            days = []
            weeks.append({"contributionDays": days})
        days.append({"date": day.isoformat(), "contributionCount": 0, "contributionLevel": "NONE"})
    return {"weeks": weeks, "totalContributions": 0}


class CalendarTest(unittest.TestCase):
    def test_actual_activity_and_motion(self):
        calendar = sample()
        calendar["totalContributions"] = 12
        calendar["weeks"][-1]["contributionDays"][-1].update(
            contributionCount=12, contributionLevel="FOURTH_QUARTILE"
        )
        svg = render(calendar)
        root = ET.fromstring(svg)
        self.assertIn("12 contributions", "".join(root.itertext()))
        self.assertEqual(root.find(".//*[@id='cells4']").get("d"), "M780 98h11v11h-11Z")
        self.assertEqual(len(root.findall(".//{*}animateTransform")), 2)
        self.assertIn("prefers-reduced-motion", svg)
        self.assertEqual(svg, render(calendar))

    def test_reduced_motion_preserves_all_the_data(self):
        calendar = sample()
        moving = ET.fromstring(render(calendar))
        still = ET.fromstring(render(calendar, animated=False))
        self.assertFalse(still.findall(".//{*}animateTransform"))
        self.assertFalse(still.findall(".//*[@class='motion']"))
        self.assertEqual(list(still.itertext())[:2], list(moving.itertext())[:2])
        for i in range(5):
            cell = f".//*[@id='cells{i}']"
            self.assertEqual(still.find(cell).get("d"), moving.find(cell).get("d"))

    def test_leap_year_and_partial_weeks(self):
        calendar = sample(date(2023, 12, 30), 367)
        root = ET.fromstring(render(calendar))
        grid = root.find(".//*[@id='cells0']").get("d")
        self.assertEqual(grid.count("M"), 367)
        self.assertTrue(grid.startswith("M52 168"))
        self.assertIn("M794 84", grid)
        self.assertIn("2023", "".join(root.itertext()))
        self.assertIn("2024", "".join(root.itertext()))
        labels = [t.text for t in root.findall(".//{*}text") if t.get("y") == "71"]
        self.assertEqual(labels, "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())

    def test_partial_first_month_in_short_window(self):
        root = ET.fromstring(render(sample(date(2024, 1, 2), 365)))
        labels = [t.text for t in root.findall(".//{*}text") if t.get("y") == "71"]
        self.assertEqual(labels, "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())

    def test_incomplete_or_inconsistent_data(self):
        invalid = sample()
        invalid["weeks"][12]["contributionDays"].pop()
        for data in (invalid, sample(length=150), dict(sample(), totalContributions=123)):
            with self.assertRaises(ValueError):
                render(data)


if __name__ == "__main__":
    unittest.main()
