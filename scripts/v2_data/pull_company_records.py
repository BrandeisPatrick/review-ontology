"""Get the open company record (Companies House linked data, by number) for each linked supplier.
Usage: python -I pull_company_records.py <numbers.json> <out.json>"""
import sys,json,time,urllib.request,urllib.error,concurrent.futures as cf,os
nos=json.load(open(sys.argv[1])); out=sys.argv[2]; R=json.load(open(out)) if os.path.exists(out) else {}
def get(n):
    for k in range(3):
        try:
            r=urllib.request.urlopen(urllib.request.Request(f'http://data.companieshouse.gov.uk/doc/company/{n}.json',headers={'User-Agent':'research-helper/1.0'}),timeout=20); return n,json.load(r)['primaryTopic']
        except urllib.error.HTTPError as e:
            if e.code==404: return n,None
            time.sleep(2)
        except Exception: time.sleep(1)
    return n,'ERR'
with cf.ThreadPoolExecutor(6) as ex: R.update(dict(ex.map(get,[n for n in nos if n not in R or R[n]=='ERR'])))
json.dump(R,open(out,'w')); print(len(R),'errors',sum(v=='ERR' for v in R.values()),'not on live register',sum(v is None for v in R.values()))
