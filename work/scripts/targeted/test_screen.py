"""Isolated checks. No network calls, keys or research model outputs."""
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import screen as s


class MeterTest(unittest.TestCase):
    def setUp(self):
        self.counted = []
        for key in s.IDS:
            self.counted.extend([dict(id=key, stage="count", event="reserve", hold=0),
                                 dict(id=key, stage="count", event="success", nano_usd=0)])
        self.record = dict(id=s.IDS[0], stage="send", event="reserve", hold=s.RESERVATION)
        self.finished = dict(id=s.IDS[0], stage="send", event="success", nano_usd=123400)

    def test_all_counts_first(self):
        with self.assertRaises(s.Hold):
            s.permit(self.counted[:-2], s.IDS[0], "send")

    def test_scope(self):
        with self.assertRaises(s.Hold):
            s.permit(self.counted, "another", "send")

    def test_stop_after_uncertain_delivery(self):
        for suffix in ([self.record], [self.record, dict(self.record, event="unresolved")]):
            with self.assertRaises(s.Hold):
                s.permit(self.counted + suffix, s.IDS[1], "send")

    def test_cannot_repeat(self):
        rows = self.counted + [self.record, self.finished]
        self.assertFalse(s.permit(rows, s.IDS[0], "send"))
        self.assertTrue(s.permit(rows, s.IDS[1], "send"))
        with self.assertRaises(s.Hold):
            s.permit(rows + [self.record], s.IDS[1], "send")

    def test_budget_exact_equality_and_over(self):
        threshold = s.RESERVATION + self.finished["nano_usd"]
        rows = self.counted + [self.record, self.finished]
        with mock.patch.object(s, "CAP", threshold):
            self.assertTrue(s.permit(rows, s.IDS[1], "send"))
        with mock.patch.object(s, "CAP", threshold - 1), self.assertRaises(s.Hold):
            s.permit(rows, s.IDS[1], "send")

    def test_tariff(self):
        self.assertEqual(s.checked_usage(dict(input_tokens=1000, output_tokens=200)), (1000, 200, 200000))
        self.assertEqual(s.checked_usage(dict(input_tokens=16000, output_tokens=512))[-1], s.RESERVATION)
        self.assertLess(14 * s.RESERVATION, s.CAP)

    def test_fail_closed(self):
        normal = dict(input_tokens=10, output_tokens=20)
        for patch in (dict(input_tokens=16001), dict(output_tokens=513), dict(output_tokens=0),
                      dict(service_tier="priority"), dict(cache_creation_input_tokens=1),
                      dict(server_tool_use={"web_search_requests": 1}), dict(input_tokens=None)):
            with self.assertRaises(s.Hold):
                s.checked_usage({**normal, **patch})
        for patch in (dict(model="wrong"), dict(stop_reason="refusal"), dict(stop_reason="max_tokens")):
            with self.assertRaises(s.Hold):
                s.check_response({**dict(model=s.MODEL, usage=normal), **patch}, "send")

    def test_count_bounds(self):
        for n in [0, -1, None, True, 8001]:
            with self.assertRaises(s.Hold):
                s.check_response(dict(input_tokens=n), "count")

    def test_simulated_timeout_never_retried(self):
        with TemporaryDirectory(dir=s.PRIVATE.parent) as tmp, \
             mock.patch.object(s, "PRIVATE", Path(tmp)), \
             mock.patch.object(s, "LEDGER", Path(tmp) / "fake.jsonl"), \
             mock.patch.object(s.urllib.request, "build_opener") as opener:
            opener.return_value.open.side_effect = TimeoutError()
            with self.assertRaises(s.Hold):
                s.call(s.IDS[0], "send", {}, "inert-test-value")
            self.assertEqual(opener.return_value.open.call_count, 1)
            self.assertEqual([x["event"] for x in s.read_rows()], ["reserve", "unresolved"])
            with self.assertRaises(s.Hold):
                s.permit(self.counted + s.read_rows(), s.IDS[1], "send")


if __name__ == "__main__":
    unittest.main()
