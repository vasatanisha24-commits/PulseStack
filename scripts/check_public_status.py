"""Validate an explicitly published, already-existing status page without writing data."""
import argparse
import json
import re
from urllib.parse import urlsplit,parse_qs
from smoke_check import base_url,fetch,wait_for_health


def parse_link(value):
    parts=urlsplit(value)
    if parts.path not in ('','/') or parts.fragment or parts.username or parts.password:
        raise ValueError('Use the published frontend status-page link')
    params=parse_qs(parts.query,keep_blank_values=True)
    if set(params)!={'status'} or len(params['status'])!=1 or not re.fullmatch('[A-Za-z0-9_-]{32}',params['status'][0]):
        raise ValueError('Expected one valid public status identifier')
    return base_url(parts.scheme+'://'+parts.netloc),params['status'][0]


def verify_payload(value):
    if not isinstance(value,dict) or set(value)!={'title','overall_status','services','incidents'}:
        raise ValueError('Unexpected public status response shape')
    if not isinstance(value['title'],str) or value['overall_status'] not in ('unknown','degraded','operational','paused'):
        raise ValueError('Invalid public status summary')
    for name,keys,limit in (('services',{'label','status','checked_at'},30),('incidents',{'label','opened_at','resolved_at'},20)):
        rows=value[name]
        if not isinstance(rows,list) or len(rows)>limit:raise ValueError('Unexpected public list size')
        for row in rows:
            if not isinstance(row,dict) or set(row)!=keys or not isinstance(row['label'],str):
                raise ValueError('Unexpected fields in public status response')
            if name=='services' and row['status'] not in ('operational','unavailable','pending','paused'):raise ValueError('Invalid public service state')
            if any(v is not None and not isinstance(v,str) for v in row.values()):
                raise ValueError('Unexpected values in public status response')
    return True


def verify_link(value,wait=0):
    origin,slug=parse_link(value)
    wait_for_health(origin,wait)
    code,headers,body=fetch(origin,'/api/endpoints/status-page/public/'+slug)
    if code!=200:raise RuntimeError('Public status page is unavailable; verify publication and link')
    if 'no-store' not in headers.get('Cache-Control','') or 'noindex' not in headers.get('X-Robots-Tag',''):
        raise RuntimeError('Missing public status privacy headers')
    verify_payload(json.loads(body))
    print('PASS published status shape, anonymous access, and privacy headers')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('link');parser.add_argument('--wait',type=int,default=0)
    args=parser.parse_args()
    try:verify_link(args.link,args.wait)
    except (ValueError,RuntimeError,OSError,AttributeError) as exc:parser.exit(1,'Status check failed: '+str(exc)+'\n')

if __name__=='__main__':main()
