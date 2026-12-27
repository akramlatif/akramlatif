from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from scripts.stats import render


class ProfileChecks(unittest.TestCase):
    def test_public_only_and_missing_language(self):
        repo = dict(private=False, fork=False, language="A&B", stargazers_count=3, forks_count=2)
        svg = render([repo, dict(repo, private=True), dict(repo, fork=True), dict(repo, language=None)])
        values = [node.text for node in ET.fromstring(svg).findall(".//{*}text")]
        self.assertEqual(values, ["2", "Repositories", "6", "Stars", "4", "Forks", "A&B", "1"])

    def test_empty_response_preserves_card(self):
        with self.assertRaises(ValueError):
            render([])

    def test_profile_assets(self):
        for image in ("banner", "stats"):
            self.assertTrue(ET.parse(f"assets/{image}.svg").getroot().tag.endswith("}svg"))
        for image in ("guardian", "prooflearn"):
            self.assertTrue(Path(f"assets/{image}.png").read_bytes().startswith(b"\x89PNG"))
