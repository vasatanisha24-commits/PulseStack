"""Read-only smoke check. No credentials, test users, or write operations."""
import argparse
import json
from urllib.parse import urlsplit
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError,URLError

APP='PulseStack'
PROTECTED='/api/endpoints/'
READY=False


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        return None


def base_url(value):
    parsed=urlsplit(value)
    if parsed.scheme not in ('http','https') or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path not in ('','/'):
        raise ValueError('Provide an HTTP(S) origin without a path, query, or credentials')
    if parsed.scheme=='http' and parsed.hostname not in ('127.0.0.1','localhost','::1'):
        raise ValueError('Use HTTPS for non-local hosts')
    return value.rstrip('/')


def fetch(origin,path):
    opener=build_opener(NoRedirect())
    request=Request(origin+path,headers={'User-Agent':APP+'-smoke/1','Accept':'application/json,text/html'})
    try:response=opener.open(request,timeout=8)
    except HTTPError as error:response=error
    with response:
        raw=response.read(2*1024*1024+1)
        if len(raw)>2*1024*1024:raise RuntimeError('Unexpectedly large response: '+path)
        return response.code,response.headers,raw


def checks(url):
    origin=base_url(url)
    code,headers,body=fetch(origin,'/')
    if code!=200 or 'text/html' not in headers.get('Content-Type','').lower() or b'id="root"' not in body:
        raise RuntimeError('Frontend shell did not load')
    print('PASS frontend shell')
    code,_,body=fetch(origin,'/health')
    if code!=200 or json.loads(body).get('status')!='healthy':raise RuntimeError('API health failed')
    print('PASS API health')
    if READY:
        code,_,body=fetch(origin,'/ready')
        if code!=200 or json.loads(body).get('status')!='ready':raise RuntimeError('API readiness failed')
        print('PASS database readiness')
    code,headers,_=fetch(origin,PROTECTED)
    if code not in (401,403):raise RuntimeError('Protected endpoint did not reject anonymous access')
    if APP=='Finora' and 'no-store' not in headers.get('Cache-Control',''):
        raise RuntimeError('Protected API response is missing no-store')
    print('PASS anonymous access rejected')
    return True


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url',help='Example: http://127.0.0.1:8082 or https://your-host.example')
    args=parser.parse_args()
    try:checks(args.url)
    except (ValueError,RuntimeError,URLError,OSError,AttributeError) as exc:
        parser.exit(1,'Smoke check failed: '+str(exc)+'\n')
    print(APP+' smoke checks passed. No records written.')

if __name__=='__main__':main()
