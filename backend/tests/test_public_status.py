from unittest import TestCase
from app.public_status import new_slug,valid_slug,overall_state


class PublicStatusTests(TestCase):
    def test_tokens(self):
        a,b=new_slug(),new_slug()
        self.assertTrue(valid_slug(a));self.assertNotEqual(a,b)
        for bad in ('','../../x','a'*33,None):self.assertFalse(valid_slug(bad))

    def test_status_never_converts_missing_checks_to_success(self):
        self.assertEqual(overall_state([]),'unknown')
        self.assertEqual(overall_state(['operational','pending']),'unknown')
        self.assertEqual(overall_state(['operational','unavailable']),'degraded')
        self.assertEqual(overall_state(['paused']),'paused')
        self.assertEqual(overall_state(['operational','operational']),'operational')
