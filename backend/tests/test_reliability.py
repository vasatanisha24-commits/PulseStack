from datetime import datetime, timedelta, timezone
from unittest import TestCase
from app.reliability import check_reliability, incident_overlap_seconds


class ReliabilityTests(TestCase):
    def test_no_checks_is_not_perfect_availability(self):
        result = check_reliability(0, 0)
        self.assertIsNone(result['success_rate'])
        self.assertEqual(result['status'], 'no_data')
        self.assertTrue(result['low_sample_count'])

    def test_target_boundary_uses_exact_counts(self):
        self.assertEqual(check_reliability(1000, 999)['status'], 'meeting_target')
        self.assertEqual(check_reliability(999, 998)['status'], 'below_target')

    def test_failure_budget(self):
        result = check_reliability(100, 97, 9900)
        self.assertEqual(result['allowed_failed_checks'], 1)
        self.assertEqual(result['excess_failed_checks'], 2)
        self.assertEqual(result['success_rate'], 97)

    def test_invalid_counts_or_target(self):
        for args in [(1, 2), (-1, 0), (2, 1, 8999), (1, 1, 10001)]:
            with self.assertRaises(ValueError):
                check_reliability(*args)

    def test_full_target(self):
        self.assertEqual(check_reliability(100, 100, 10000)['status'], 'meeting_target')
        self.assertEqual(check_reliability(100, 99, 10000)['status'], 'below_target')

    def test_incident_started_before_window(self):
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        end = start + timedelta(hours=1)
        opened = (start - timedelta(hours=2)).replace(tzinfo=None)
        self.assertEqual(incident_overlap_seconds(opened, start + timedelta(minutes=10), start, end), 600)

    def test_unresolved_incident_clipped_to_report_end(self):
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        end = start + timedelta(hours=1)
        self.assertEqual(incident_overlap_seconds(start + timedelta(minutes=45), None, start, end), 900)

    def test_outside_window_has_zero_overlap(self):
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        end = start + timedelta(hours=1)
        self.assertEqual(incident_overlap_seconds(end + timedelta(minutes=1), None, start, end), 0)
