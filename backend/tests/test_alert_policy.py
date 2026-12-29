import unittest
from app.alert_policy import should_raise_alert


class Tests(unittest.TestCase):
    def test_threshold_and_duplicate(self):
        self.assertFalse(should_raise_alert(1, 2))
        self.assertTrue(should_raise_alert(2, 2))
        self.assertFalse(should_raise_alert(3, 2, True))

    def test_invalid_configuration(self):
        for threshold in (0, 11, 1.5, True):
            with self.assertRaises(ValueError):
                should_raise_alert(2, threshold)
