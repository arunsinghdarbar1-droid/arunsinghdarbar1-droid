import os
import unittest
from unittest.mock import patch

import bot


@patch.dict(os.environ, {"GITHUB_REPOSITORY": "u/project", "DRY_RUN": "true"})
class ReportTests(unittest.TestCase):
    repo = dict(owner={"login": "u"}, full_name="u/project", name="project",
                default_branch="main", private=False, archived=False, disabled=False)

    def test_queue(self):
        item = dict(updated_at="2020-01-01T00:00:00Z", labels=[])
        data = [[self.repo, dict(self.repo, private=True)],
                {"workflow_runs": [dict(id=2, conclusion="failure")]},
                [dict(item, number=1), dict(item, number=2, pull_request={}),
                 dict(item, number=3, pull_request={}, draft=True)]]
        with patch("bot.api", side_effect=data) as api:
            report = bot.portfolio()
            self.assertEqual(api.call_count, 3)
        self.assertIn("1. Investigate", report)
        self.assertIn("2. Review", report)
        self.assertIn("3. Triage", report)
        self.assertIn("| 1 | 2 | 1 |", report)

    def test_missing_run(self):
        with patch("bot.api", side_effect=RuntimeError("unavailable")):
            self.assertEqual(bot.build_status("u/project", "main"), ("unavailable", None))

    @patch("bot.portfolio", return_value="preview")
    def test_preview(self, _):
        with patch("bot.api", return_value=[]) as api:
            bot.main()
            self.assertEqual(api.call_count, 1)
            self.assertEqual(api.call_args.args[0], "GET")

    def test_human_issue(self):
        self.assertFalse(bot.is_report(dict(user={"login": "u"}, body=bot.MARKER)))
