import io
import json
import unittest
import urllib.error
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from still_alive.cli import main, render_markdown, render_text
from still_alive.core import assess, demo_data, fetch_repo, parse_repo_arg

NOW = datetime(2026, 12, 15, tzinfo=timezone.utc)


def make_data(push_days=3, release_days=12, open_issues=8, stars=1234,
              forks=123, archived=False):
    return {
        "full_name": "someone/project",
        "html_url": "https://github.com/someone/project",
        "description": "",
        "pushed_at": (NOW - timedelta(days=push_days)).isoformat() if push_days is not None else None,
        "archived": archived,
        "open_issues": open_issues,
        "stars": stars,
        "forks": forks,
        "latest_release_at": (NOW - timedelta(days=release_days)).isoformat() if release_days is not None else None,
    }


class ParseRepoArgTests(unittest.TestCase):
    def test_plain_owner_repo(self):
        self.assertEqual(parse_repo_arg("psf/black"), ("psf", "black"))

    def test_full_url_and_subpaths(self):
        self.assertEqual(parse_repo_arg("https://github.com/psf/black"), ("psf", "black"))
        self.assertEqual(parse_repo_arg("https://github.com/psf/black/issues/1"), ("psf", "black"))
        self.assertEqual(parse_repo_arg("github.com/psf/black.git"), ("psf", "black"))

    def test_ssh_form(self):
        self.assertEqual(parse_repo_arg("git@github.com:psf/black.git"), ("psf", "black"))

    def test_invalid(self):
        for bad in ("", "justoneword", "https://example.com/a/b", "a/b/c"):
            with self.assertRaises(ValueError):
                parse_repo_arg(bad)


class AssessTests(unittest.TestCase):
    def test_recent_project_is_alive(self):
        result = assess(make_data(), now=NOW, lang="zh")
        self.assertEqual(result["verdict"], "alive")
        self.assertGreaterEqual(result["score"], 70)
        self.assertTrue(result["reasons"])

    def test_archived_always_archived_and_capped(self):
        result = assess(make_data(archived=True), now=NOW)
        self.assertEqual(result["verdict"], "archived")
        self.assertLessEqual(result["score"], 10)

    def test_old_famous_project_is_dead(self):
        result = assess(make_data(push_days=1200, release_days=1200,
                                  open_issues=3, stars=50000, forks=5000), now=NOW)
        self.assertEqual(result["verdict"], "dead")

    def test_slowing_and_dormant_caps(self):
        slowing = assess(make_data(push_days=300, release_days=200), now=NOW)
        self.assertEqual(slowing["verdict"], "slowing")
        dormant = assess(make_data(push_days=600, release_days=600,
                                   open_issues=300, stars=500, forks=50), now=NOW)
        self.assertEqual(dormant["verdict"], "dormant")

    def test_no_release_is_tolerated(self):
        result = assess(make_data(release_days=None), now=NOW, lang="zh")
        self.assertEqual(result["verdict"], "alive")
        self.assertIsNone(result["signals"]["days_since_release"])
        self.assertTrue(any("Release" in r for r in result["reasons"]))

    def test_score_stays_within_bounds(self):
        for kwargs in (dict(push_days=0, release_days=0, open_issues=0, stars=10**6, forks=10**5),
                       dict(push_days=5000, release_days=None, open_issues=99999, stars=0, forks=0)):
            result = assess(make_data(**kwargs), now=NOW)
            self.assertGreaterEqual(result["score"], 0)
            self.assertLessEqual(result["score"], 100)


class FetchTests(unittest.TestCase):
    def test_missing_release_404_is_tolerated(self):
        repo_json = {
            "full_name": "a/b", "html_url": "https://github.com/a/b",
            "description": "x", "pushed_at": "2026-12-01T00:00:00Z",
            "archived": False, "open_issues_count": 2,
            "stargazers_count": 10, "forks_count": 1,
        }

        def fake_get(path, token=None):
            if path.endswith("/releases/latest"):
                raise urllib.error.HTTPError(path, 404, "Not Found", None, None)
            return repo_json

        with patch("still_alive.core._api_get", side_effect=fake_get):
            data = fetch_repo("a", "b")
        self.assertIsNone(data["latest_release_at"])
        self.assertEqual(data["stars"], 10)


class RenderAndCliTests(unittest.TestCase):
    def test_render_text_and_markdown_zh(self):
        result = assess(demo_data(now=NOW), now=NOW, lang="zh")
        text = render_text(result, demo=True)
        self.assertIn("还活着", text)
        self.assertIn("离线示例数据", text)
        md = render_markdown(result, demo=True)
        self.assertIn("# still-alive: demo/example-project", md)
        self.assertIn("/100", md)

    def test_cli_demo_json(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(["--demo", "--lang", "zh", "--format", "json"])
        self.assertEqual(code, 0)
        payload = json.loads(out.getvalue())
        self.assertTrue(payload["demo"])
        self.assertIn(payload["verdict"], ("alive", "slowing", "dormant", "dead", "archived"))


if __name__ == "__main__":
    unittest.main()
