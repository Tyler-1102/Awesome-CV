"""Download public KF datasets through data.go.kr's documented page flow."""
import csv, hashlib, html, io, json, re, subprocess, time, zipfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode

BASE = Path(__file__).resolve().parent
(BASE/'raw').mkdir(exist_ok=True)
(BASE/'metadata').mkdir(exist_ok=True)
HOST='https://www.data.go.kr'

def fetch(url, data=None):
    args=['curl','-fsSL','--max-time','45','--retry','1',url]
    if data is not None: args += ['--data',urlencode(data)]
    return subprocess.check_output(args)

def listing(page):
    u=HOST+'/tcs/dss/selectDataSetList.do?'+urlencode({'keyword':'"한국국제교류재단"','dType':'FILE','size':40,'perPage':40,'currentPage':page})
    b=fetch(u); (BASE/'metadata'/f'listing_{page}.html').write_bytes(b)
    return re.findall(r'<a href="(/data/\d+/fileData.do)">(.*?)</a>',b.decode(),re.S)

items={}
for page in [1,2]:
    for u,t in listing(page):
        t=re.sub('<[^>]*>','',html.unescape(t)).strip()
        if t.startswith('한국국제교류재단_'): items[u]=t

def collect(item):
    path,title=item; pk=path.split('/')[2]
    out={'id':pk,'title':title,'url':HOST+path,'retrieved':'2026-11-04'}
    try:
        content=fetch(out['url']); s=content.decode()
        (BASE/'metadata'/f'{pk}.html').write_bytes(content)
        ld=re.search(r'<script type="application/ld\+json">(.*?)</script>',s,re.S)
        if ld: out['schema']=json.loads(ld.group(1))
        m=re.search(r"fn_fileDataDown\('([^']*)',\s*'([^']*)',\s*'([^']*)',\s*'([^']*)',\s*'([^']*)'",s)
        if not m: raise ValueError('No direct download button')
        p,detail,atch,sn,hist=m.groups()
        meta=json.loads(fetch(HOST+'/tcs/dss/selectFileDataDownload.do',{'publicDataPk':p,'publicDataDetailPk':detail,'atchFileId':atch,'fileDetailSn':sn,'publicDataTyCode':'PR0051'}))
        (BASE/'metadata'/f'{pk}_download.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
        if not meta.get('status'): raise ValueError(str(meta))
        params={'atchFileId':meta['atchFileId'],'fileDetailSn':meta['fileDetailSn']}
        limit=json.loads(fetch(HOST+'/cmm/cmm/check-limit.json',params))
        if limit.get('needCaptcha'): raise ValueError('Captcha required; no bypass attempted')
        params['dataNm']=title
        blob=fetch(HOST+'/cmm/cmm/fileDownload.do?'+urlencode(params))
        if b'<html' in blob[:300].lower() or b'<!doctype' in blob[:300].lower(): raise ValueError('HTML returned instead of file')
        ext='pdf' if blob.startswith(b'%PDF') else 'csv'
        if blob[:2]==b'PK':
            ext='xlsx' if 'xl/workbook.xml' in zipfile.ZipFile(io.BytesIO(blob)).namelist() else 'zip'
        target=BASE/'raw'/f'{pk}.{ext}';target.write_bytes(blob)
        out.update(file=str(target.relative_to(BASE)),bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest(),download_url=HOST+'/cmm/cmm/fileDownload.do?'+urlencode(params))
        if ext=='csv':
            for enc in ['utf-8-sig','cp949','utf-16','euc-kr']:
                try: text=blob.decode(enc);break
                except UnicodeError: continue
            else: raise ValueError('Unknown encoding')
            rows=list(csv.reader(io.StringIO(text)))
            out.update(encoding=enc,rows=len(rows)-1,columns=rows[0],sample=rows[1:3])
            with (BASE/'raw'/f'{pk}_utf8.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
        print(pk,title,out.get('rows'),out.get('columns'),flush=True)
    except Exception as e:
        out['error']=str(e);print('ERROR',pk,str(e)[:180],flush=True)
    return out

with ThreadPoolExecutor(max_workers=4) as pool: result=list(pool.map(collect,items.items()))
(BASE/'manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print('TOTAL',len(result),'DOWNLOADED',sum('file' in x for x in result),flush=True)
