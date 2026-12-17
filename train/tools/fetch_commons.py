"""Download freely-licensed photos from Wikimedia Commons for training (with attribution log).
usage: python fetch_commons.py OUT_DIR PER_QUERY
"""
import sys,os,json,time,csv,re,urllib.request,urllib.parse
OUT=sys.argv[1];PER=int(sys.argv[2])
UA={'User-Agent':'FieldVisionTrainer/0.1 (educational object-detection dataset; contact via project repo)'}
QUERIES={  # search term -> folder tag (teacher labels boxes later; tag is only for bookkeeping)
 'hydraulic excavator':'excavator','excavator mine':'excavator','excavator construction site':'excavator',
 'dump truck':'dump_truck','haul truck mine':'dump_truck','mining dump truck':'dump_truck','tipper truck':'dump_truck',
 'bulldozer':'bulldozer','crawler dozer':'bulldozer',
 'wheel loader':'wheel_loader','front loader construction':'wheel_loader',
 'open pit mine trucks':'mixed','quarry machinery':'mixed'}
OK=re.compile(r'^(cc0|cc-zero|public domain|pd|cc by( |-)?\d|cc by-sa( |-)?\d|cc-by|cc-by-sa)',re.I)
def get(url,tries=6):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429,503) or k==tries-1: raise
            wait=int(e.headers.get('Retry-After') or 0) or 20*(k+1);print('  rate-limited, wait',wait,'s',flush=True);time.sleep(wait)
def api(params):
    return json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(params)))
os.makedirs(os.path.join(OUT,'images'),exist_ok=True)
logp=os.path.join(OUT,'attribution.csv');seen=set()
if os.path.exists(logp):
    seen={r['title'] for r in csv.DictReader(open(logp,encoding='utf-8'))}
logf=open(logp,'a',newline='',encoding='utf-8');w=csv.writer(logf)
if not seen:w.writerow(['file','tag','title','license','artist','source_url'])
for q,tag in QUERIES.items():
    got=0;cont={}
    while got<PER:
        p={'action':'query','format':'json','generator':'search','gsrnamespace':6,'gsrsearch':q+' filetype:bitmap','gsrlimit':50,
           'prop':'imageinfo','iiprop':'url|extmetadata|size','iiurlwidth':960,**cont}
        d=api(p);pages=(d.get('query') or {}).get('pages',{})
        for pg in sorted(pages.values(),key=lambda x:x.get('index',0)):
            if got>=PER:break
            t=pg['title']
            if t in seen:continue
            ii=(pg.get('imageinfo') or [{}])[0];m=ii.get('extmetadata',{})
            lic=(m.get('LicenseShortName',{}).get('value') or '').strip()
            if not OK.match(lic) or ii.get('width',0)<400:continue
            th=ii.get('thumburl') or ii.get('url')
            fn=f"{tag}_{len(seen):05d}.jpg"
            try:
                b=get(th)
                open(os.path.join(OUT,'images',fn),'wb').write(b)
            except Exception as e:
                print('skip',t,e);continue
            artist=re.sub('<[^>]+>','',m.get('Artist',{}).get('value',''))[:120]
            w.writerow([fn,tag,t,lic,artist,ii.get('descriptionurl','')]);seen.add(t);got+=1
            time.sleep(1.0)
        logf.flush()
        if 'continue' not in d:break
        cont=d['continue']
    print(f'{q!r}: {got}')
print('total',len(seen))
