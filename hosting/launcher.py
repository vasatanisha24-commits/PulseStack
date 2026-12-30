"""Single-container web-service supervisor: backend first, then public gateway."""
import signal
import subprocess
import sys
import threading
import time
from urllib.request import build_opener,ProxyHandler
from urllib.error import URLError

HEALTH='/health'
STOP=threading.Event()


def probe():
    try:
        with build_opener(ProxyHandler({})).open('http://127.0.0.1:8000'+HEALTH,timeout=1) as response:
            return response.status==200
    except (URLError,OSError):
        return False


def wait_ready(process,check=probe,timeout=60,clock=time.monotonic,pause=time.sleep,stop=None):
    deadline=clock()+timeout
    while clock()<deadline:
        if (stop and stop.is_set()) or process.poll() is not None:return False
        if check():return True
        pause(.4)
    return False


def supervise(children,stop=STOP,pause=time.sleep):
    while not stop.is_set():
        if any(child.poll() is not None for child in children):return 1
        pause(.3)
    return 0


def terminate(children,timeout=8):
    active=[child for child in reversed(children) if child.poll() is None]
    for child in active:
        try:child.terminate()
        except ProcessLookupError:pass
    deadline=time.monotonic()+timeout
    for child in active:
        try:child.wait(timeout=max(0,deadline-time.monotonic()))
        except subprocess.TimeoutExpired:
            try:child.kill()
            except ProcessLookupError:pass
            child.wait()


def main():
    for name in ('SIGTERM','SIGINT'):
        signal.signal(getattr(signal,name),lambda *_:STOP.set())
    children=[]
    try:
        backend=subprocess.Popen([sys.executable,'-m','uvicorn','app.main:app','--host','127.0.0.1','--port','8000','--proxy-headers','--forwarded-allow-ips','127.0.0.1','--no-access-log'],cwd='/app')
        children.append(backend)
        if not wait_ready(backend,stop=STOP):
            if STOP.is_set():return 0
            print('Backend did not become ready',file=sys.stderr,flush=True);return 1
        print('Backend ready; starting same-origin web gateway',flush=True)
        gateway=subprocess.Popen(['nginx','-e','stderr','-c','/app/hosting/nginx.conf','-g','daemon off;'])
        children.append(gateway)
        return supervise(children)
    finally:
        terminate(children)


if __name__=='__main__':raise SystemExit(main())
