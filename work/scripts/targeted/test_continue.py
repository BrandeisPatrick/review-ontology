"""No provider connection, API keys, private input or real receipt required."""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import continue_screen as c

s = c.s


def receipt(reason='end_turn', **changes):
    usage = dict(input_tokens=606, output_tokens=1024 if reason == 'max_tokens' else 150,
                 service_tier='standard', speed='standard', inference_geo='global',
                 cache_creation_input_tokens=0, cache_read_input_tokens=0)
    usage.update(changes)
    return s.encode(dict(type='message', role='assistant', model=s.MODEL,
                         content=[dict(type='text', text='A synthetic review response. ' * 5)],
                         usage=usage, stop_reason=reason))


class Controls(unittest.TestCase):
    def setUp(self):
        self.rows = []
        self.files = {}
        self.packets = {k:dict(model=s.MODEL, system='offline', messages=[dict(content=k)])
                        for k in s.IDS}

    def replay(self):
        return c.replay(self.rows, self.packets, self.files.__getitem__, set(self.files))

    def record(self, index, attempt, response):
        task = c.slot(index, attempt, self.packets)
        self.rows.append(dict(task, event='reserve', hold=c.HOLD))
        self.files[c.filename(task, 'request')] = c.body(self.packets[task['id']])
        self.files[c.filename(task, 'receipt')] = response
        self.rows.append(dict(task, **c.inspect_receipt(response)))

    def test_retains_first_cost_and_only_next_is_hippo_retry(self):
        task, amount = self.replay()
        self.assertEqual((task['id'], task['attempt'], amount), ('hipporag2', 2, 551700))
        with self.assertRaises(s.Hold):
            c.slot(0, 2, self.packets)
        with self.assertRaises(s.Hold):
            c.slot(1, 3, self.packets)

    def test_body_changes_only_settings(self):
        prior = self.packets[s.IDS[1]]
        result = json.loads(c.body(prior))
        self.assertEqual(result, {**prior, 'max_tokens':1024, 'thinking':{'type':'disabled'},
                                  'output_config':{'effort':'low'}})

    def test_price_and_limits(self):
        self.assertEqual(c.HOLD, 2112000)
        self.assertEqual(c.INITIAL_COST + 11*c.HOLD, 23783700)
        self.assertEqual(c.inspect_receipt(receipt(input_tokens=16000,output_tokens=1024))['nano_usd'], c.HOLD)
        with mock.patch.object(s, 'CAP', c.INITIAL_COST+c.HOLD):
            self.assertIsNotNone(self.replay()[0])
        with mock.patch.object(s, 'CAP', c.INITIAL_COST+c.HOLD-1), self.assertRaises(s.Hold):
            self.replay()

    def test_no_duplicate_of_completed(self):
        self.record(1, 2, receipt())
        self.record(1, 2, receipt())
        with self.assertRaises(s.Hold):
            self.replay()

    def test_missing_reservation_or_receipt_outside_log(self):
        self.record(1, 2, receipt())
        self.rows.pop()
        with self.assertRaises(s.Hold):
            self.replay()
        self.rows.clear()
        with self.assertRaises(s.Hold):
            self.replay()

    def test_unresolved_or_tampered(self):
        self.record(1, 2, receipt())
        self.rows[-1]['event'] = 'unresolved'
        with self.assertRaises(s.Hold):
            self.replay()
        self.rows[-1]['event'] = 'complete'
        self.rows[-1]['nano_usd'] = 0
        with self.assertRaises(s.Hold):
            self.replay()

    def test_second_cutoff_stops(self):
        self.record(1, 2, receipt('max_tokens'))
        with self.assertRaises(s.Hold):
            self.replay()

    def test_refusal_stops_even_when_cost_known(self):
        self.record(1, 2, receipt('refusal'))
        self.assertGreater(self.rows[-1]['nano_usd'], 0)
        with self.assertRaises(s.Hold):
            self.replay()

    def test_third_attempt_cannot_be_made(self):
        self.record(1, 2, receipt())
        self.record(2, 1, receipt('max_tokens'))
        self.record(2, 2, receipt('max_tokens'))
        with self.assertRaises(s.Hold):
            self.replay()

    def test_full_series_with_maximum_number_of_confirmed_cutoffs(self):
        self.record(1, 2, receipt())
        for i in range(2,7):
            self.record(i, 1, receipt('max_tokens'))
            task, _ = self.replay()
            self.assertEqual((task['id'], task['attempt']), (s.IDS[i], 2))
            self.record(i, 2, receipt())
        task, total = self.replay()
        self.assertIsNone(task)
        self.assertEqual(total, 551700 + 6*(60600+75000) + 5*(60600+512000))
        self.assertEqual(len(self.files), 22)

    def test_reused_provider_id(self):
        distinct = [s.encode(dict(id=k)) for k in ('first', 'second')]
        c.unique_ids(distinct)
        with self.assertRaises(s.Hold):
            c.unique_ids(distinct + distinct[:1])

    def test_http_error_offline(self):
        import io
        task, _ = self.replay()
        error = c.urllib.error.HTTPError('https://offline.invalid', 400, 'test', {},
                                         io.BytesIO(b'inert error'))
        with mock.patch.object(c, 'exclusive_write') as files, mock.patch.object(s, 'write_row') as log, \
             mock.patch.object(c.urllib.request, 'build_opener') as opener:
            opener.return_value.open.side_effect = error
            with self.assertRaises(s.Hold):
                c.send_one(task, c.body(self.packets[task['id']]), 'inert')
            self.assertEqual(opener.return_value.open.call_count, 1)
            self.assertEqual(files.call_args.args, (c.filename(task,'http-error'), b'inert error'))
            self.assertEqual(log.call_args.args[0]['event'], 'unresolved')

    def test_wrong_price(self):
        for changes in [dict(output_tokens=1025), dict(input_tokens=16001), dict(input_tokens=True),
                        dict(speed='fast'), dict(inference_geo='other'), dict(service_tier='priority'),
                        dict(cache_read_input_tokens=12), dict(server_tool_use={'web_search_requests':1})]:
            with self.assertRaises(s.Hold):
                c.inspect_receipt(receipt(**changes))

    def test_timeout_reservation_remains(self):
        task, _ = self.replay()
        with mock.patch.object(c, 'exclusive_write') as files, mock.patch.object(s, 'write_row') as log, \
             mock.patch.object(c.urllib.request, 'build_opener') as opener:
            opener.return_value.open.side_effect = TimeoutError()
            with self.assertRaises(s.Hold):
                c.send_one(task, c.body(self.packets[task['id']]), 'inert')
            self.assertEqual(opener.return_value.open.call_count,1)
            self.assertEqual(files.call_count, 1)
            self.rows.extend([x.args[0] for x in log.call_args_list])
            self.assertEqual([r['event'] for r in self.rows], ['reserve','unresolved'])
            with self.assertRaises(s.Hold):
                self.replay()


if __name__ == '__main__':
    unittest.main()
