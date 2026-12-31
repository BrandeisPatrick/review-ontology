"""Synthetic code-only checks. No private HTML, names, decisions or storage."""
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_replies as c
import prepare_review as r


class TestReply(unittest.TestCase):
    def setUp(self):
        self.doc = r.render([('artificial', [('start', str(i), 'end') for i in range(4)])],
                            [(f'Test {i}', 'example') for i in range(321)])
        self.title = re.search(r.VERSION + '-[0-9a-f]{16}', self.doc)[0]
        self.one = '\n'.join([self.title, 'Incomplete, 4 of 325', 'Mask 1 · P01', 'Unsure 1 · P02',
                              'Clear 2 · P03–P04', 'Pending 321 · N001–N321'])
        self.two = '\n'.join([self.title, 'Incomplete, 321 of 325', 'Mask 0 · none', 'Unsure 0 · none',
                              'Clear 321 · N001–N321', 'Pending 4 · P01–P04'])

    def check(self, *parts):
        return c.check_replies(self.doc, r.VERSION, *parts)

    def test_partial_and_accumulation(self):
        self.assertEqual(len(self.check(self.one).outstanding()), 323)
        result = self.check(self.two, self.one, self.one)
        self.assertEqual(result.counts(), dict(Clear=323, Mask=1, Unsure=1, Pending=0))
        self.assertEqual(result.outstanding(), ('P01','P02'))
        self.assertEqual(result, self.check(self.one, self.two))
        self.assertNotIn('P01', repr(result))

    def test_incomplete_lines_and_header(self):
        for attempt in ['', 'OK', self.one[:-2], self.one.replace('4 of', '5 of'),
                        self.one.replace(self.title,'another'), self.one + '\nprivate comment',
                        self.one.replace('Pending', 'Other'), self.one.replace('Clear 2','Clear 3')]:
            with self.assertRaises(c.InvalidReview) as error:
                self.check(attempt)
            self.assertNotIn('private comment', str(error.exception))

    def test_bad_ranges(self):
        for invalid in ['P04–P03','P03, P03','P03–N001','P03, P05','P03, P01','P03, P04x',
                        'P03, P4','P03-P03, P04','P03, N003']:
            with self.assertRaises(c.InvalidReview):
                self.check(self.one.replace('P03–P04', invalid))

    def test_omitted_code_and_conflicts(self):
        with self.assertRaises(c.InvalidReview):
            self.check(self.one.replace('321 · N001','320 · N002'))
        change = self.one.replace('Mask 1 · P01','Mask 0 · none').replace('Clear 2 ·', 'Clear 3 · P01,')
        with self.assertRaises(c.InvalidReview):
            self.check(self.one, change)

    def test_digest_and_layout(self):
        for d in [self.doc.replace('Test 0','Test x'),self.doc.replace('N300','N301'),
                  self.doc.replace('<tbody>', ''), self.doc.replace(self.title,'bad')]:
            with self.assertRaises(c.InvalidReview):
                c.check_replies(d, r.VERSION, self.one)

    def test_all_reviewed_still_may_require_followup(self):
        all_rows = self.one.replace('Incomplete, 4 of 325','Reviewed all 325').replace(
            'Clear 2 · P03–P04','Clear 323 · P03–P04, N001–N321').replace(
            'Pending 321 · N001–N321','Pending 0 · none')
        self.assertEqual(self.check(all_rows).outstanding(), ('P01','P02'))
        self.assertEqual(self.check(all_rows.replace('–','-')),self.check(all_rows))


if __name__ == '__main__':
    unittest.main()
