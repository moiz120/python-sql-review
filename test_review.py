import sqlite3
import unittest
from review import booking_share, group_overlap, urgent_metrics, EVENTS


class ReviewTests(unittest.TestCase):
    def test_current_status(self):
        self.assertEqual(booking_share(), (0.8, 0.4))

    def test_arrival_order_does_not_change_result(self):
        self.assertEqual(booking_share(events=reversed(EVENTS))[1], 0.4)

    def test_zero_event_lead_stays_in_denominator(self):
        self.assertEqual(booking_share((8,), ()), (0.0, 0.0))

    def test_empty_cohort_has_undefined_rate(self):
        self.assertEqual(booking_share((), ()), (None, None))

    def test_revision_tie_uses_larger_event_id(self):
        events = [(5, 1, 3, 'cancelled'), (4, 1, 3, 'booked')]
        self.assertEqual(booking_share((1,), events)[1], 0.0)

    def test_unknown_lead_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            booking_share((1,), [(1, 2, 1, 'booked')])

    def test_overlap_lists_each_lead_once(self):
        self.assertEqual(group_overlap([2, 2, 1], [1, 2, 2, 4]), [1, 2])

    def test_clean_split(self):
        self.assertEqual(group_overlap([1, 1, 2], [3, 3]), [])

    def test_high_accuracy_misses_urgent(self):
        self.assertEqual(urgent_metrics([0]*9 + [1], [0]*10), (0.9, 0, 1))

    def test_no_actual_urgent(self):
        self.assertEqual(urgent_metrics([0, 0], [0, 1]), (0.5, None, 0))

    def test_partial_recall(self):
        self.assertEqual(urgent_metrics([1, 1, 0, 0], [1, 0, 1, 0]), (0.5, 0.5, 1))

    def test_bad_input(self):
        for actual, predicted in [([], []), ([0], [1, 0]), ([0], [2])]:
            with self.subTest(actual=actual, predicted=predicted):
                with self.assertRaises(ValueError):
                    urgent_metrics(actual, predicted)


if __name__ == '__main__':
    unittest.main()

