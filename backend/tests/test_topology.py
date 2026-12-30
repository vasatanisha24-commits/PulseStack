from unittest import TestCase
from app.topology import service_state, valid_latency


class TopologyTests(TestCase):
    def test_state_precedence_and_unknown_data(self):
        self.assertEqual(service_state(False, False), 'paused')
        self.assertEqual(service_state(True, None), 'pending')
        self.assertEqual(service_state(True, True), 'operational')
        self.assertEqual(service_state(True, False), 'unavailable')

    def test_bad_latency_is_not_a_number(self):
        for value in (None, -1, float('nan'), float('inf')):
            self.assertIsNone(valid_latency(value))
        self.assertEqual(valid_latency(0), 0)
