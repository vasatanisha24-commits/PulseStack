import threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from unittest import TestCase
from smoke_check import APP,PROTECTED,READY,base_url,checks


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=='/':status,kind,body=200,'text/html',b'<html><div id="root"></div></html>'
        elif self.path=='/health':status,kind,body=200,'application/json',b'{"status":"healthy"}'
        elif self.path=='/ready':status,kind,body=200,'application/json',b'{"status":"ready"}'
        elif self.path==PROTECTED:status,kind,body=401,'application/json',b'{}'
        else:status,kind,body=404,'text/plain',b'unknown'
        self.send_response(status);self.send_header('Content-Type',kind)
        if self.path==PROTECTED:self.send_header('Cache-Control','no-store')
        self.end_headers();self.wfile.write(body)
    def log_message(self,*args):pass


class SmokeCheckTests(TestCase):
    def test_origin_validation(self):
        self.assertEqual(base_url('https://example.com/'),'https://example.com')
        for value in ('http://example.com','https://example.com/path','http://user@localhost','https://example.com?q=a'):
            with self.assertRaises(ValueError):base_url(value)

    def test_local_smoke_check(self):
        with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:self.assertTrue(checks(f'http://127.0.0.1:{server.server_port}'))
            finally:server.shutdown();thread.join(timeout=3)
