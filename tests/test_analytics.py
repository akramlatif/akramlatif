from datetime import date, timedelta
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from scripts.activity import chart, month_keys, streaks
from scripts.gallery import update, PROJECTS


class AnalyticsTests(unittest.TestCase):
    def test_streak_break_and_missing_day(self):
        days = [(date(2026, 1, i), n) for i, n in enumerate([1, 3, 0, 1], 1)]
        self.assertEqual(streaks(days), (1, 2))
        self.assertEqual(streaks(days[:-1]), (0, 2))
        with self.assertRaises(ValueError):
            streaks(days[::2])

    def test_months_and_empty_activity(self):
        self.assertEqual(month_keys(date(2026, 1, 5))[0], date(2025, 2, 1))
        days = [(date(2025, 1, 1) + timedelta(days=i), 0) for i in range(365)]
        ET.fromstring(chart(days, []))

    def test_refresh_is_stable_and_preserves_other_sections(self):
        source = "intro\n<!-- gallery -->\nold\n<!-- /gallery -->\nfooter"
        repos = [dict(name=name, private=False, fork=False, language="Python",
                      pushed_at="2026-01-01", archived=False, stargazers_count=5,
                      forks_count=1) for name, *_ in PROJECTS]
        repos[0]["private"] = True
        result = update(source, repos)
        self.assertEqual(result, update(result, repos))
        self.assertNotIn(repos[0]["name"], result)
        self.assertIn("1 fork<br>", result)
        self.assertIn('srcset="assets/previews/nova.gif"', result)
        self.assertIn('src="assets/previews/nova.png"', result)
        self.assertTrue(result.startswith("intro") and result.endswith("footer"))
        with self.assertRaises(ValueError):
            update("no gallery markers", repos)

    def test_gallery_uses_uniform_previews(self):
        import struct
        text = Path("README.md").read_text(encoding="utf-8")
        gif = Path("assets/previews/nova.gif").read_bytes()
        self.assertEqual(gif[:6], b"GIF89a")
        self.assertEqual(struct.unpack("<HH", gif[6:10]), (900, 600))
        self.assertIn('srcset="assets/previews/nova.gif"', text)
        for _, _, name, _ in PROJECTS:
            path = Path(f"assets/previews/{name}.png")
            self.assertEqual(struct.unpack(">II", path.read_bytes()[16:24]), (900, 600))
            self.assertIn(f'src="{path.as_posix()}" width="100%"', text)
        self.assertEqual(text.count('<td width="50%" valign="top">'), len(PROJECTS))

    def test_readme_separators(self):
        text = Path("README.md").read_text(encoding="utf-8")
        self.assertNotIn(" ? ", text)
        self.assertNotIn("\ufffd", text)

    def test_all_graphics(self):
        for path in Path("assets").rglob("*.svg"):
            ET.parse(path)
