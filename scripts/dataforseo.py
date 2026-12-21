"""DataForSEO Google Ads volume. Dry run unless --live is explicitly set."""
import argparse, base64, datetime, json, os, subprocess, sys, time, urllib.request
from pathlib import Path

BASE='https://api.dataforseo.com/v3/keywords_data/google_ads/'
MARKETS={'en':('en',None),'zh-TW':('zh-TW',None),'zh-CN':('zh-CN',None),'ja':('ja',2392),'ko':('ko',2410)}

def plan(data):
    if not isinstance(data,dict) or not data: raise ValueError('expected market object')
    jobs=[]
    for market,words in data.items():
        if market not in MARKETS or not isinstance(words,list) or not words: raise ValueError('invalid market or empty list')
        lang,loc=MARKETS[market]
        keys={}
        for w in words:
            if not isinstance(w,str) or not w.strip() or len(w)>80 or len(w.split())>10: raise ValueError('invalid keyword')
            keys.setdefault(' '.join(w.lower().split()),[]).append(w)
        if len(keys)>1000: raise ValueError('over 1000 keywords per batch')
        task=dict(language_code=lang,keywords=list(keys),search_partners=False)
        if loc: task['location_code']=loc
        jobs.append((market,task,keys))
    return jobs

def token():
    name='DATAFORSEO_API_KEY'
    s=os.environ.get(name,'').strip().encode()
    if not s:
        cmd=['security','find-generic-password','-s','agenvoy','-a',name,'-w'] if sys.platform=='darwin' else ['secret-tool','lookup','service','agenvoy','account',name]
        try: s=subprocess.run(cmd,capture_output=True).stdout.strip()
        except OSError: s=b''
    if not all(s.partition(b':')): raise ValueError('DATAFORSEO_API_KEY required: API login:API password')
    return 'Basic '+base64.b64encode(s).decode()

def api(auth,path,task=None):
    body=json.dumps([task]).encode() if task else None
    req=urllib.request.Request(BASE+path,body,{'Content-Type':'application/json'})
    req.add_unredirected_header('Authorization',auth)
    with urllib.request.urlopen(req,timeout=30) as f: return json.load(f)

def result(raw):
    if raw.get('status_code')!=20000 or len(raw.get('tasks') or [])!=1: raise ValueError('API status '+str(raw.get('status_code')))
    t=raw['tasks'][0]
    if t.get('status_code')!=20000: raise ValueError('task status '+str(t.get('status_code')))
    return t.get('result') or []

def rows(raw,keys):
    hits={}
    for r in result(raw): hits.setdefault(r['keyword'].lower(),[]).append(r)
    out=[]
    for k,original in keys.items():
        matches=hits.get(k,[])
        r=matches[0] if len(matches)==1 else {}
        v=r.get('search_volume')
        state='review' if r.get('spell') or len(matches)>1 else 'unknown' if v is None else 'known'
        out.append(dict(keyword=k,original=original,status=state,search_volume=v,monthly_searches=r.get('monthly_searches'),spell=r.get('spell')))
    return out

def main():
    p=argparse.ArgumentParser(); p.add_argument('input',nargs='?',type=Path); p.add_argument('--live',type=Path); p.add_argument('--check',action='store_true'); a=p.parse_args()
    if a.check:
        if a.live or a.input: p.error('check only')
        auth=token(); print([r['language_code'] for r in result(api(auth,'languages')) if r['language_code'] in MARKETS]); return
    if not a.input: p.error('input JSON required')
    jobs=plan(json.loads(a.input.read_text(encoding='utf8')))
    print(json.dumps({'planned_requests':len(jobs),'tasks':[t for _,t,_ in jobs]},ensure_ascii=False))
    if not a.live: return
    auth=token(); languages={r['language_code'] for r in result(api(auth,'languages'))}
    if set(a for a,_,_ in jobs)-languages: raise ValueError('unsupported language: '+str(set(m for m,_,_ in jobs)-languages))
    a.live.mkdir(exist_ok=False,mode=0o700)
    for i,(m,t,keys) in enumerate(jobs):
        if i: time.sleep(5.1)
        raw=api(auth,'search_volume/live',t)
        record=dict(source=BASE+'search_volume/live',fetched=datetime.datetime.now(datetime.timezone.utc).isoformat(),request=t,response=raw)
        (a.live/(m+'.raw.json')).write_text(json.dumps(record,ensure_ascii=False),encoding='utf8')
        print(m,'USD',raw.get('cost'))
        data=rows(raw,keys)
        (a.live/(m+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
        print(m,'known',sum(r['status']=='known' for r in data),'of',len(data))

if __name__=='__main__':
    try: main()
    except (ValueError,OSError,KeyError,TypeError) as e: sys.exit(str(e))
