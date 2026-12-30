"""Read-only smoke check including a bounded cold-start wait and built assets."""
import argparse
import json
import re
import time
from html.parser import HTMLParser
from urllib.parse import urlsplit
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError,URLError

APP='PulseStack'
PROTECTED='/api/endpoints/'
READY=False


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):return None


def base_url(value):
    parsed=urlsplit(value)
    if parsed.scheme not in ('http','https') or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path not in ('','/'):
        raise ValueError('Provide an HTTP(S) origin without a path, query, or credentials')
    if parsed.scheme=='http' and parsed.hostname not in ('127.0.0.1','localhost','::1'):
        raise ValueError('Use HTTPS for non-local hosts')
    return value.rstrip('/')


def fetch(origin,path):
    opener=build_opener(NoRedirect())
    request=Request(origin+path,headers={'User-Agent':APP+'-smoke/2','Accept':'*/*'})
    try:response=opener.open(request,timeout=8)
    except HTTPError as error:response=error
    with response:
        raw=response.read(2*1024*1024+1)
        if len(raw)>2*1024*1024:raise RuntimeError('Unexpectedly large response: '+path)
        return response.code,response.headers,raw


def json_status(body):
    try:value=json.loads(body)
    except (ValueError,UnicodeError):return None
    return value.get('status') if isinstance(value,dict) else None


def wait_for_health(origin,wait=0,clock=time.monotonic,pause=time.sleep,request=fetch):
    if type(wait) is not int or not 0<=wait<=180:raise ValueError('Wait must be 0 to 180 seconds')
    deadline=clock()+wait
    while True:
        try:
            code,headers,body=request(origin,'/health')
            if code==200 and json_status(body)=='healthy':return
            transient=code in (502,503,504) or (code==200 and 'text/html' in headers.get('Content-Type','').lower())
            if not transient:raise RuntimeError('API health failed')
        except (URLError,TimeoutError):
            pass
        remaining=deadline-clock()
        if remaining<=0:raise RuntimeError('API health not ready; wake the demo or inspect its service logs')
        pause(min(4,remaining))


class Assets(HTMLParser):
    def __init__(self):
        super().__init__();self.scripts=[];self.styles=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='script' and a.get('type')=='module' and a.get('src'):self.scripts.append(a['src'])
        if tag=='link' and a.get('rel')=='stylesheet' and a.get('href'):self.styles.append(a['href'])


def asset_paths(body):
    parser=Assets();parser.feed(body.decode('utf-8'))
    if not parser.scripts:raise RuntimeError('Built module script missing from frontend shell')
    items=list(dict.fromkeys([(path,'js') for path in parser.scripts]+[(path,'css') for path in parser.styles]))
    if len(items)>12:raise RuntimeError('Unexpected number of entry assets')
    for path,_ in items:
        parts=urlsplit(path)
        if parts.scheme or parts.netloc or parts.query or parts.fragment or not re.fullmatch(r'/assets/[A-Za-z0-9._/-]+',parts.path) or '..' in parts.path.split('/'):
            raise RuntimeError('Unexpected frontend asset origin or path')
    return items


def checks(url,wait=0):
    origin=base_url(url)
    wait_for_health(origin,wait);print('PASS API health')
    code,headers,body=fetch(origin,'/')
    if code!=200 or 'text/html' not in headers.get('Content-Type','').lower() or b'id="root"' not in body:
        raise RuntimeError('Frontend shell did not load')
    print('PASS frontend shell')
    for path,kind in asset_paths(body):
        code,headers,body=fetch(origin,path);mime=headers.get('Content-Type','').lower()
        valid=('javascript' in mime) if kind=='js' else ('text/css' in mime)
        if code!=200 or not body or not valid:raise RuntimeError('Frontend entry asset did not load: '+path)
    print('PASS built frontend entry assets')
    if READY:
        code,_,body=fetch(origin,'/ready')
        if code!=200 or json_status(body)!='ready':raise RuntimeError('API readiness failed')
        print('PASS database readiness')
    code,headers,_=fetch(origin,PROTECTED)
    if code not in (401,403):raise RuntimeError('Protected endpoint did not reject anonymous access')
    if APP=='Finora' and 'no-store' not in headers.get('Cache-Control',''):
        raise RuntimeError('Protected API response is missing no-store')
    print('PASS anonymous access rejected')
    return True


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url',help='Example: https://your-host.example')
    parser.add_argument('--wait',type=int,default=0,help='Cold-start wait in seconds (0-180)')
    args=parser.parse_args()
    try:checks(args.url,args.wait)
    except (ValueError,RuntimeError,URLError,OSError,AttributeError) as exc:parser.exit(1,'Smoke check failed: '+str(exc)+'\n')
    print(APP+' smoke checks passed. No records written.')

if __name__=='__main__':main()
