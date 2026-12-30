import threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from unittest import TestCase
from unittest.mock import Mock
from smoke_check import PROTECTED,base_url,checks,asset_paths,wait_for_health


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=='/':status,kind,body=200,'text/html',b'<html><script type="module" src="/assets/app.js"></script><link rel="stylesheet" href="/assets/app.css"><div id="root"></div></html>'
        elif self.path=='/assets/app.js':status,kind,body=200,'application/javascript',b'console.log("demo")'
        elif self.path=='/assets/app.css':status,kind,body=200,'text/css',b'body{}'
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

    def test_asset_allowlist_and_missing_module(self):
        self.assertEqual(asset_paths(b'<script type="module" src="/assets/app.js"></script>'),[('/assets/app.js','js')])
        for html in (b'<html></html>',b'<script type="module" src="//elsewhere.example/assets/x.js"></script>',b'<script type="module" src="/assets/../api/anything"></script>'):
            with self.assertRaises(RuntimeError):asset_paths(html)

    def test_cold_start_wait_and_permanent_error(self):
        fetch=Mock(side_effect=[(503,{},b''),(200,{'Content-Type':'text/html'},b'waking'),(200,{},b'{"status":"healthy"}')])
        wait_for_health('https://example.com',10,clock=Mock(side_effect=[0,0,4]),pause=lambda _:None,request=fetch)
        self.assertEqual(fetch.call_count,3)
        with self.assertRaises(RuntimeError):wait_for_health('https://example.com',0,request=lambda *_:(404,{},b''))
        with self.assertRaises(RuntimeError):wait_for_health('https://example.com',0,request=lambda *_:(503,{},b''))

    def test_local_smoke_check(self):
        with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:self.assertTrue(checks(f'http://127.0.0.1:{server.server_port}'))
            finally:server.shutdown();thread.join(timeout=3)
