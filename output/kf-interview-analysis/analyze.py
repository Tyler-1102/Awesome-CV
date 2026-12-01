"""Reproducible descriptive analysis. Run with the bundled Python runtime."""
import csv, io, json, re, zipfile
from pathlib import Path
import pandas as pd

BASE=Path(__file__).resolve().parent
OUT=BASE/'tables';OUT.mkdir(exist_ok=True)
manifest=json.loads((BASE/'manifest.json').read_text())

# Correct extension from file contents; the original downloaded bytes stay intact.
for r in manifest:
    if r['id']=='15059889':
        src=BASE/r['file'];dst=BASE/'raw/15059889.pdf'
        if src!=dst and src.exists():src.rename(dst)
        r['file']='raw/15059889.pdf';r.pop('error',None);r['format']='PDF'
    elif r['id']=='15147090':
        src=BASE/r['file'];dst=BASE/'raw/15147090.xlsx'
        if src!=dst and src.exists():src.rename(dst)
        r['file']='raw/15147090.xlsx';r['format']='XLSX'
    elif 'rows'in r:r['format']='CSV'
    else:r['format']='ZIP'
(BASE/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))

data={r['id']:pd.read_csv(BASE/'raw'/f"{r['id']}_utf8.csv",dtype=str,keep_default_na=False) for r in manifest if 'rows'in r}
for d in data.values():d.columns=d.columns.str.strip()
def save(d,name):
    d.to_csv(OUT/(name+'.csv'),index=False,encoding='utf-8-sig')
    return d
def counts(d,col):return d[col].value_counts().rename_axis(col).reset_index(name='기록수')
def native(x):
    if hasattr(x,'item'):return x.item()
    if isinstance(x,Path):return str(x)
    raise TypeError(type(x))

profiles=[]
for r in manifest:
    d=data.get(r['id']); meta=r.get('schema',{})
    record={'ID':r['id'],'자료명':r['title'],'형식':r['format'],'원자료행수':r.get('rows',''),'자료기준명':meta.get('alternateName',''),'포털수정일':meta.get('dateModified',''),'출처':r['url'],'비고':''}
    if d is not None:
        record['완전중복행수']=int(d.duplicated().sum())
        periods={}
        for c in d:
            if any(t in c for t in ['연도','년도','일자','시작일','생성일','게시일','작성일']):
                years=d[c].str.extract(r'((?:19|20)\d{2})',expand=False).dropna()
                if len(years):periods[c]=f'{years.min()}~{years.max()}'
        wide=[int(c[:4]) for c in d if re.fullmatch(r'\d{4}년',c)]
        if wide:periods['연도열']=f'{min(wide)}~{max(wide)}'
        record['관측기간']=json.dumps(periods,ensure_ascii=False)
        record['열별빈칸수']=json.dumps({c:int(d[c].str.strip().eq('').sum()) for c in d if d[c].str.strip().eq('').any()},ensure_ascii=False)
    profiles.append(record)
save(pd.DataFrame(profiles),'00_inventory')
results={'scope':{'files':len(manifest),'csv_files':len(data),'csv_rows':sum(len(x) for x in data.values())}}

# Survey: unweighted sample statistics. No population weights provided.
s=pd.read_excel(BASE/'raw/15147090.xlsx',sheet_name='DATA')
g=pd.read_excel(BASE/'raw/15147090.xlsx',sheet_name='변수가이드')
save(g,'01_survey_codebook')
N=len(s);aware=s.A4.ge(3);post=s.A8.ge(3);important=s.A15.ge(4)
stats={
    'respondents':N,'unique_respondent_ids':int(s.IDX.nunique()),
    'awareness_n':int(aware.sum()),'awareness_pct':aware.mean()*100,
    'importance_n':int(important.sum()),'importance_pct':important.mean()*100,
    'post_awareness_n':int(post.sum()),'post_awareness_pct':post.mean()*100,
    'unaware_but_important_n':int((~aware & important).sum()),
    'unaware_but_important_pct':(~aware & important).mean()*100,
    'post_gained_n':int((~aware & post).sum()),'post_lost_n':int((aware & ~post).sum()),
    'purpose_agree_pct':s.A16.ge(4).mean()*100,
    'future_role_growth_pct':s.A20.ge(4).mean()*100,
    'age_counts':s.SQ2.value_counts().sort_index().to_dict(),
    'weights_available':False,
}
save(pd.DataFrame([{'지표':k,'값':v,'분모':N} for k,v in stats.items() if isinstance(v,(int,float))]),'02_survey_summary')
byage=[]
for age,t in s.groupby('SQ2'):
    byage.append({'연령대':{1:'19~29세',2:'30~39세',3:'40~49세',4:'50~59세',5:'60~69세'}.get(age,str(age)),'응답자수':len(t),'인지응답수':int(t.A4.ge(3).sum()),'인지비율':t.A4.ge(3).mean(),'중요응답수':int(t.A15.ge(4).sum()),'중요비율':t.A15.ge(4).mean()})
save(pd.DataFrame(byage),'03_survey_age')
save(pd.crosstab(s.A4,s.A15).rename_axis('A4코드').reset_index(),'04_survey_awareness_importance')
interest=[]
for i,label in enumerate(['정책현황과 우수사례','교육 및 전문가 강좌','논문 및 학술정보','공모전 등 참여정보','인턴십 등 국제교류 지원','현대 대중문화','전통문화','해외문화 전시공연','한국 관련 오류 시정','기타'],1):
    v=s[f'A14_{i}'];yes=v.eq(i) # checked below against observed coding
    observed=v.dropna().unique().tolist()
    # Multiple-answer fields store the selected response code in the matching column.
    assert all(x==i for x in observed),(i,observed)
    interest.append({'관심콘텐츠':label,'선택수':int(yes.sum()),'전체응답자수':N,'선택비율':yes.mean()})
save(pd.DataFrame(interest).sort_values('선택수',ascending=False),'05_survey_interests')
results['survey']=stats

# Human exchanges: each record is a country, values are the portal's annual counts.
exchange=[];exchange_country=[]
for id,label in [('15060037','해외유력인사초청'),('15112880','해외차세대지도자교류'),('15036917','해외전시지원'),('15112877','해외공연지원')]:
    d=data[id]
    for c in d:
        if re.fullmatch(r'\d{4}년',c):
            values=pd.to_numeric(d[c],errors='raise')
            overseas=d['국가'].ne('대한민국')
            exchange.append({'사업':label,'연도':int(c[:4]),'원자료수치합계':int(values.sum()),'양수기록국가수':int(values.gt(0).sum()),'대한민국기록값':int(values[~overseas].sum()),'대한민국제외합계':int(values[overseas].sum()),'대한민국제외양수국가수':int((values.gt(0)&overseas).sum())})
            for (_,r),val in zip(d.iterrows(),values):
                if val>0:exchange_country.append({'사업':label,'연도':int(c[:4]),'국가':r['국가'],'지역':r['지역'],'원자료수치':int(val)})
save(pd.DataFrame(exchange),'06_exchange_annual')
save(pd.DataFrame(exchange_country),'07_exchange_country')
results['exchange_latest']=[x for x in exchange if x['연도']>=2019 and x['사업']in ['해외유력인사초청','해외차세대지도자교류']]

# e-School record grain lacks term/session; keep identical records, flag ambiguity.
e=data['15133221'];es=[]
for y,t in e.groupby('사업연도',sort=True):
    es.append({'사업연도':int(y),'수신대학별강의기록수':len(t),'발신대학명종수':t['발신대학명'].nunique(),'수신대학명종수':t['수신대학명'].nunique(),'강의명종수':t['강의명'].nunique(),'완전중복행수':int(t.duplicated().sum())})
save(pd.DataFrame(es),'08_eschool_annual')
save(counts(e[e.사업연도.eq('2025')],'수신대학명'),'09_eschool_recipients_2025')
results['eschool']=es

# Academic infrastructure inventory and funded professorship installations are distinct populations.
a=data['15041591'];p=data['3064822']
save(counts(a,'지역'),'10_academic_region')
save(counts(p,'지역'),'11_professorship_region')
degree=['한국학제공형태학사','한국학제공형태석사','한국학제공형태박사','한국학제공형태교양어학원','한국학제공형태세종학당','한국학제공형태코리아코너']
countries=[]
for country,t in a.groupby('국가'):
    r={'국가':country,'운영현황기록수':len(t),'대학명종수':t.대학명.nunique()}
    r.update({c:int(t[c].eq('Y').sum()) for c in degree});countries.append(r)
save(pd.DataFrame(countries).sort_values('운영현황기록수',ascending=False),'12_academic_country')
save(counts(p,'국가'),'13_professorship_country')
save(counts(p,'분야'),'14_professorship_fields')
recent=p[p.설치연도.astype(int).ge(2020)]
results['academic']={'inventory_records':len(a),'country_labels':a.국가.nunique(),'university_names':a.대학명.nunique(),'duplicates':int(a.duplicated().sum()),'degree_counts':{c:int(a[c].eq('Y').sum())for c in degree},'professorship_records':len(p),'prof_university_names':p.대학명.nunique(),'prof_countries':p.국가.nunique(),'prof_north_america':int(p.지역.eq('북미').sum()),'prof_us':int(p.국가.eq('미국').sum()),'recent_prof_records':len(recent),'recent_prof_countries':recent.국가.value_counts().to_dict()}

# Financial cash receipts/payments. Never call the difference operating profit or budget.
for id,col,tag in [('15124041','수입금액','income'),('15124042','지출금액','payments')]:
    d=data[id].copy();d[col]=pd.to_numeric(d[col].str.replace(',',''),errors='raise')
    group='항' if tag=='income' else '단위사업'
    save(d.groupby(['회계연도',group],as_index=False)[col].sum(),f'15_{tag}_annual_category')
    save(d.groupby(['회계연도','회계월'],as_index=False)[col].sum(),f'16_{tag}_monthly')
    if tag=='payments':
        d25=d[d.회계연도.eq('2025')]
        result=d25.groupby('단위사업')[col].sum().sort_values(ascending=False)
        results['payments_2025_won']=result.to_dict()
    else:results['income_2025_won']=d[d.회계연도.eq('2025')].groupby('항')[col].sum().to_dict()

# Civilian projects and policy project names. Counts are records, not reach/outcomes.
c=data['15147096']
save(c.groupby(['활동연도','활동국가또는대상']).size().reset_index(name='프로젝트기록수'),'17_citizen_project_targets')
save(c.assign(온라인표기=c.활동국가또는대상.eq('온라인')).groupby('활동연도').agg(기록수=('활동명','size'),온라인표기수=('온라인표기','sum')).reset_index(),'18_citizen_project_annual')
for id,tag in [('15003442','policy'),('15083941','us_network'),('15003452','museum'),('15059850','central_asia')]:
    d=data[id];save(d[d.사업연도.ge('2023')],f'19_{tag}_recent')
    save(counts(d,'사업연도').sort_values('사업연도'),f'20_{tag}_annual')

# Fan-community categories. Membership field is overlapping platform accounts, not persons.
f=data['15147103'].copy();f['분류정리']=f.동호회구분.str.strip()
save(counts(f,'분류정리'),'21_fan_categories')
results['fan']={'records':len(f),'music_records':int(f.분류정리.str.startswith('음악').sum()),'raw_category_count':f.동호회구분.nunique(),'trimmed_category_count':f.분류정리.nunique(),'missing_membership':int(f.동호회수.str.strip().eq('').sum()),'duplicate_records':int(f.duplicated().sum()),'duplicate_nonblank_urls':int(f[f.동호회주소.str.strip().ne('')].동호회주소.duplicated().sum())}

# WBS: retain original gaps/ordering, do not fill down misaligned records.
w=data['15161390'];target=w[w.세사업명.isin(['차세대지도자교류','해외유력인사초청(단체)','해외유력인사초청(개인)'])]
save(target,'22_invitation_WBS')
results['wbs']={'rows':len(w),'blank_business_names':int(w.세사업명.str.strip().eq('').sum()),'fully_blank_rows':int(w.apply(lambda c:c.str.strip().eq('')).all(axis=1).sum()),'invitation_rows':len(target),'invitation_business_counts':target.세사업명.value_counts().to_dict()}

# ASEAN archive: inspect metadata without unpacking or rendering the images.
if (BASE/'raw/15162758.zip').exists():
    z=zipfile.ZipFile(BASE/'raw/15162758.zip');meta=next(n for n in z.namelist() if n.endswith('.xlsx'))
    ax=pd.ExcelFile(io.BytesIO(z.read(meta)),engine='openpyxl')
    results['asean']={'archive_entries':len(z.namelist()),'image_files':sum(n.lower().endswith(('.jpg','.jpeg','.png'))for n in z.namelist()),'sheets':ax.sheet_names}
    for i,sheet in enumerate(ax.sheet_names):
        d=pd.read_excel(ax,sheet_name=sheet);save(d,f'23_asean_metadata_{i}');results['asean'][sheet]={'shape':d.shape,'columns':d.columns.tolist()}
else:
    d=pd.read_csv(OUT/'23_asean_metadata_0.csv',keep_default_na=False)
    results['asean']={'metadata_records':len(d),'archive_audit':'Not repeated: using extracted metadata snapshot included in compact package'}

(BASE/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2,default=native))
print(json.dumps(results,ensure_ascii=False,indent=2,default=native))
