import io
import json
import os
import unittest
from unittest.mock import patch
import fieldreport as f


class Reports(unittest.TestCase):
    def setUp(self):
        with open("demo.json", encoding="utf-8") as source:
            self.data = json.load(source)

    def test_duplicates_and_coverage(self):
        r = f.summarize(self.data)
        self.assertEqual((r["reported"], r["reported_percent"]), (19, "63.3"))
        self.assertEqual(r["counts"], {"ok": 2, "review": 1, "missing": 1})

    def test_conflict(self):
        self.data["reports"][0]["text"] = "Visits: 2"
        with self.assertRaises(ValueError):
            f.summarize(self.data)

    def test_multiple_updates(self):
        self.data["reports"].append(dict(id="4", rep="A", text="Visits: 7"))
        self.assertEqual(f.summarize(self.data)["reported"], 10)

    def test_invalid_plan(self):
        self.data["plans"]["A"] = 0
        with self.assertRaises(ValueError):
            f.summarize(self.data)

    def test_invented(self):
        self.assertEqual(f.summarize(self.data, lambda msg: 42)["reported"], 0)

    def test_zero(self):
        self.assertEqual(f.offline("Визиты: 0"), 0)

    def test_timeout(self):
        def fail(msg):
            raise TimeoutError
        self.assertEqual(f.summarize(self.data, fail)["counts"]["api_error"], 3)

    @patch.dict(os.environ, OPENAI_API_KEY="test")
    @patch("urllib.request.urlopen")
    def test_api(self, post):
        for review in (True, False):
            part = dict(type="output_text", text=json.dumps(dict(actual=9, review=review)))
            body = dict(status="completed", output=[dict(type="message", content=[part])])
            post.return_value = io.StringIO(json.dumps(body))
            msg = "Сегодня посетил 9 точек, получил 4 заказа."
            self.assertEqual(f.extract(msg), None if review else 9)
            sent = json.loads(post.call_args.args[0].data)
            self.assertEqual(sent["input"], msg)
            self.assertFalse(sent["store"])
