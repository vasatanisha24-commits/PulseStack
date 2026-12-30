from unittest import TestCase
from unittest.mock import patch
from check_public_status import parse_link,verify_payload,verify_link
import json

SLUG='a'*32
PAYLOAD={'title':'Demo','overall_status':'operational','services':[{'label':'Example','status':'operational','checked_at':'2026-12-30T00:00:00Z'}],'incidents':[]}


class PublicStatusCheckTests(TestCase):
    def test_parse_and_strict_public_shape(self):
        self.assertEqual(parse_link('https://example.com/?status='+SLUG),('https://example.com',SLUG))
        for invalid in ('https://example.com/?status=x','https://example.com/path?status='+SLUG,'https://example.com/?status='+SLUG+'&other=x'):
            with self.assertRaises(ValueError):parse_link(invalid)
        self.assertTrue(verify_payload(PAYLOAD))
        with self.assertRaises(ValueError):verify_payload({**PAYLOAD,'owner_id':1})
        with self.assertRaises(ValueError):verify_payload({**PAYLOAD,'services':[dict(PAYLOAD['services'][0],url='private')]})

    def test_privacy_headers(self):
        with patch('check_public_status.wait_for_health'),patch('check_public_status.fetch',return_value=(200,{'Cache-Control':'no-store','X-Robots-Tag':'noindex, nofollow'},json.dumps(PAYLOAD).encode())):
            verify_link('https://example.com/?status='+SLUG)
        with patch('check_public_status.wait_for_health'),patch('check_public_status.fetch',return_value=(200,{},json.dumps(PAYLOAD).encode())):
            with self.assertRaises(RuntimeError):verify_link('https://example.com/?status='+SLUG)
