"""Exploratory associations and conservative joins; no causal-effect estimation.

Inputs are the preserved 2026-11-04 source snapshot. Outputs are separate from
the earlier descriptive analysis. Regression uses unweighted respondents.
"""
import json, math, re
from pathlib import Path
import numpy as np
import pandas as pd

P=Path(__file__).resolve().parent
O=P/'cross_tables';O.mkdir(exist_ok=True)
def save(d,name):d.to_csv(O/(name+'.csv'),index=False,encoding='utf-8-sig')
def read(id):return pd.read_csv(P/'raw'/f'{id}_utf8.csv',keep_default_na=False)
def normalize(x):return re.sub(r'\s+','',str(x)).replace('대학교','대')
def scalar(x):
    if isinstance(x,np.generic):return x.item()
    raise TypeError(type(x))
results={}

# 1. Survey associations. This outcome means interest in information, not action.
s=pd.read_excel(P/'raw/15147090.xlsx',sheet_name='DATA')
assert len(s)==5000 and s.IDX.nunique()==5000
for col,allowed in {'A4':range(1,5),'A15':range(1,6),'SQ1':[1,2],'SQ2':range(1,6),'SQ3':range(1,18),'DQ3':range(1,5)}.items():
    assert s[col].isin(allowed).all(),col
for i in range(1,11):assert s[f'A14_{i}'].dropna().eq(i).all()
s['culture']=s.A14_6.eq(6).astype(int)
s['info_interest']=(s.A14_4.eq(4)|s.A14_5.eq(5)).astype(int)
s['aware']=s.A4.ge(3).astype(int)
s['important']=s.A15.ge(4).astype(int)
s['young']=s.SQ2.le(2).astype(int)
s['agency_first']=s.A17_1.eq(5).astype(int)
s['other_interest_count']=s[[f'A14_{i}'for i in [1,2,3,7,8,9,10]]].notna().sum(axis=1)

def fit_logit(y,X):
    X=np.asarray(X,dtype=float);y=np.asarray(y,dtype=float)
    assert np.linalg.matrix_rank(X)==X.shape[1]
    b=np.zeros(X.shape[1]);converged=False
    def loglike(b):
        eta=X@b
        return float(np.sum(y*eta-np.logaddexp(0,eta)))
    for iteration in range(100):
        eta=X@b;prob=1/(1+np.exp(-np.clip(eta,-35,35)))
        w=prob*(1-prob);h=X.T@(w[:,None]*X);grad=X.T@(y-prob)
        step=np.linalg.solve(h,grad);factor=1.
        while loglike(b+factor*step)<loglike(b)-1e-10:
            factor/=2
            if factor<1e-10:raise ValueError('line search failed')
        b+=factor*step
        if np.max(np.abs(factor*step))<1e-9:converged=True;break
    assert converged
    prob=1/(1+np.exp(-np.clip(X@b,-35,35)))
    h=X.T@((prob*(1-prob))[:,None]*X)
    se=np.sqrt(np.diag(np.linalg.inv(h)))
    score=float(np.max(np.abs(X.T@(y-prob))))
    assert score<1e-6
    return b,se,{'n':len(y),'parameters':X.shape[1],'iterations':iteration+1,'max_abs_score':score,'log_likelihood':loglike(b)}

def regression(outcome,predictors,categoricals):
    x=pd.concat([s[predictors],pd.get_dummies(s[categoricals].astype(str),drop_first=True,dtype=float)],axis=1).astype(float)
    x.insert(0,'intercept',1.)
    b,se,diagnostics=fit_logit(s[outcome],x)
    rows=[]
    for j,col in enumerate(x):
        z=b[j]/se[j]
        rows.append({'변수':col,'계수':b[j],'표준오차':se[j],'오즈비':math.exp(b[j]),'95%하한':math.exp(b[j]-1.96*se[j]),'95%상한':math.exp(b[j]+1.96*se[j]),'p':math.erfc(abs(z)/math.sqrt(2))})
    return pd.DataFrame(rows),diagnostics

demo=['SQ1','SQ2','SQ3','DQ3']
models={
    'M1_demographics':('info_interest',['culture'],demo),
    'M2_full':('info_interest',['culture','aware','important'],demo),
    'M3_occupation_sensitivity':('info_interest',['culture','aware','important'],demo+['DQ4']),
    'M4_other_choices_sensitivity':('info_interest',['culture','aware','important','other_interest_count'],demo),
    'M5_agency_age':('agency_first',['young'],['SQ1','SQ3','DQ3']),
}
modelresults={}
for name,(outcome,predictors,controls)in models.items():
    coeff,diag=regression(outcome,predictors,controls);save(coeff,name)
    modelresults[name]={'outcome':outcome,'controls':controls,'diagnostics':diag,'predictors':coeff[coeff.변수.isin(predictors)].to_dict('records')}
results['models']=modelresults
# Independent closed-form validation of the unadjusted binary logit.
xx=np.column_stack([np.ones(len(s)),s.culture]);b,se,_=fit_logit(s.info_interest,xx)
ct=pd.crosstab(s.culture,s.info_interest)
direct_or=(ct.loc[1,1]*ct.loc[0,0])/(ct.loc[1,0]*ct.loc[0,1])
direct_se=math.sqrt(sum(1/ct.loc[i,j]for i in [0,1]for j in [0,1]))
assert abs(math.exp(b[1])-direct_or)<1e-10 and abs(se[1]-direct_se)<1e-10
save(ct.rename_axis('대중문화관심').reset_index(),'01_culture_information_crosstab')

byage=[]
for age,t in s.groupby('SQ2'):
    for culture,u in t.groupby('culture'):
        byage.append({'연령코드':age,'대중문화관심':culture,'n':len(u),'참여정보관심수':int(u.info_interest.sum()),'참여정보관심비율':u.info_interest.mean()})
save(pd.DataFrame(byage),'02_culture_information_age')
seg=s.groupby(['culture','info_interest']).size().rename('n').reset_index();seg['비율']=seg.n/len(s)
save(seg,'03_segments')
profiles=[]
for aware in [0,1]:
    t=s[s.aware.eq(aware)&s.important.eq(1)]
    profiles.append({'인지':aware,'중요성동의':1,'n':len(t),'참여정보관심수':int(t.info_interest.sum()),'참여정보관심비율':t.info_interest.mean(),'대중문화관심수':int(t.culture.sum()),'대중문화관심비율':t.culture.mean()})
save(pd.DataFrame(profiles),'04_importance_segment')
results['survey']={'culture_table':ct.to_dict(),'unadjusted_OR':direct_or,'segments':seg.to_dict('records'),'importance_profiles':profiles}

# BH multiplicity summary for the three substantive associations in model M2.
primary=modelresults['M2_full']['predictors']
order=sorted(range(len(primary)),key=lambda i:primary[i]['p']);q=1.
for rank in range(len(order),0,-1):
    i=order[rank-1];q=min(q,primary[i]['p']*len(order)/rank);primary[i]['BH_q_3_predictors']=q

# 2. e-School matched to the 2025 academic inventory. No fuzzy matching.
academic=read('15041591');eschool=read('15133221');names=read('15060038');chairs=read('3064822')
academic['key']=academic.대학명.map(normalize);eschool['receiver_key']=eschool.수신대학명.map(normalize)
degree=['한국학제공형태학사','한국학제공형태석사','한국학제공형태박사']
for col in degree:academic[col]=academic[col].eq('Y')
# Same country/name is one analytical unit. A type is present if any row says Y.
university=academic.groupby(['국가','key'],as_index=False)[degree].max()
ambiguous=set(university.groupby('key').국가.nunique().loc[lambda x:x>1].index)
receiver_names=eschool[eschool.사업연도.eq(2025)].수신대학명.unique()
receiver_keys={normalize(x)for x in receiver_names}-ambiguous
university['온라인기록연결']=university.key.isin(receiver_keys)
save(university,'05_academic_university_join')
audit=[]
for name in sorted(receiver_names):
    key=normalize(name);matched=university[university.key.eq(key)]
    audit.append({'수신대학명':name,'정규화키':key,'과정목록연결':len(matched)>0 and key not in ambiguous,'국가':matched.국가.iloc[0]if len(matched)==1 else'','상태':'국가동명이교 제외'if key in ambiguous else'연결'if len(matched)else'미연결'})
save(pd.DataFrame(audit),'06_academic_join_audit')
comparison=[]
for col in degree:
    for connected,t in university.groupby('온라인기록연결'):
        comparison.append({'교육형태':col,'온라인기록연결':connected,'n':len(t),'제공수':int(t[col].sum()),'제공비율':t[col].mean()})
save(pd.DataFrame(comparison),'07_degree_online_comparison')
mh=[]
for col in degree:
    num=den=0.;strata=0
    for country,t in university.groupby('국가'):
        a=int((t[col]&t.온라인기록연결).sum());b=int((t[col]&~t.온라인기록연결).sum());c=int((~t[col]&t.온라인기록연결).sum());d=int((~t[col]&~t.온라인기록연결).sum());n=len(t)
        num+=a*d/n;den+=b*c/n
        if (a+b)*(c+d)*(a+c)*(b+d)>0:strata+=1
    mh.append({'교육형태':col,'국가층화_MH오즈비':num/den,'정보기여국가수':strata})
save(pd.DataFrame(mh),'08_degree_country_stratified')
# Strict exact-name sensitivity. Country-ambiguous names remain unlinked.
strict_keys={normalize(n)for n in receiver_names if n in set(academic.대학명)}-ambiguous
strict=university.copy();strict['온라인기록연결']=strict.key.isin(strict_keys)
strict_rows=[]
for col in degree:
    for connected,t in strict.groupby('온라인기록연결'):
        strict_rows.append({'교육형태':col,'온라인기록연결':connected,'n':len(t),'제공수':int(t[col].sum()),'제공비율':t[col].mean()})
save(pd.DataFrame(strict_rows),'09_exact_name_sensitivity')
results['academic_join']={'original_records':len(academic),'university_country_units':len(university),'ambiguous_keys':sorted(ambiguous),'receiver_name_count':len(receiver_names),'matched_receiver_names':sum(x['과정목록연결']for x in audit),'matched_university_units':int(university.온라인기록연결.sum()),'comparison':comparison,'country_stratified':mh,'exact_sensitivity':strict_rows}

# 3. e-School receiver geography + standard-name country crosswalk + chairs.
lookup={}
for frame,col in [(academic,'대학명'),(names,'기관명(한글)')]:
    for _,row in frame.iterrows():lookup.setdefault(normalize(row[col]),set()).add(row.국가)
country_alias={'오스트레일리아':'호주','싱가폴':'싱가포르','중국(홍콩)':'홍콩'}
canonical_country=lambda c:country_alias.get(c,c)
chair_countries={canonical_country(c)for c in chairs.국가}
geo=[]
for name in sorted(receiver_names):
    matches=lookup.get(normalize(name),set())
    country=canonical_country(next(iter(matches)))if len(matches)==1 else''
    geo.append({'수신대학명':name,'국가':country,'국가연결가능':bool(country),'교수직설치국가목록존재':country in chair_countries if country else''})
save(pd.DataFrame(geo),'10_online_chairs_country_join')
gg=[x for x in geo if x['국가연결가능']]
results['geography']={'receiver_names':len(geo),'matched_names':len(gg),'matched_names_country_without_chair':sum(not x['교수직설치국가목록존재']for x in gg),'matched_countries':len({x['국가']for x in gg}),'matched_countries_without_chair':len({x['국가']for x in gg if not x['교수직설치국가목록존재']})}

# 4. Decomposition by sending university, 2023 vs 2025. Normalize only clear aliases.
sender_alias={'한국외국어대':'한국외대','사이버한국외국어대':'사이버한국외대','부산외국어대':'부산외대'}
eschool['sender_key']=eschool.발신대학명.map(lambda x:sender_alias.get(normalize(x),normalize(x)))
save(eschool[['발신대학명','sender_key']].drop_duplicates().sort_values('sender_key'),'11_sender_alias_audit')
count23=eschool[eschool.사업연도.eq(2023)].sender_key.value_counts();count25=eschool[eschool.사업연도.eq(2025)].sender_key.value_counts()
dc=pd.concat([count23.rename('2023'),count25.rename('2025')],axis=1).fillna(0).astype(int);dc.index.name='발신대학정리명';dc['증감']=dc['2025']-dc['2023']
dc['구분']=np.where(dc['2023'].eq(0),'2025에만 기록',np.where(dc['2025'].eq(0),'2023에만 기록','양년도 기록'))
save(dc.sort_values('증감').reset_index(),'12_sender_decomposition')
save(dc.groupby('구분')[['2023','2025','증감']].sum().reset_index(),'13_sender_decomposition_groups')
nonblank=eschool[eschool.강의명.str.strip().ne('')]
nb23=nonblank[nonblank.사업연도.eq(2023)].sender_key.value_counts();nb25=nonblank[nonblank.사업연도.eq(2025)].sender_key.value_counts()
nb=pd.concat([nb23.rename('2023'),nb25.rename('2025')],axis=1).fillna(0).astype(int);nb['증감']=nb['2025']-nb['2023'];nb.index.name='발신대학정리명'
save(nb.sort_values('증감').reset_index(),'14_sender_nonblank_title_sensitivity')
unique=eschool.drop_duplicates(['사업연도','sender_key','강의명','receiver_key'])
uq23=unique[unique.사업연도.eq(2023)].sender_key.value_counts();uq25=unique[unique.사업연도.eq(2025)].sender_key.value_counts()
uq=pd.concat([uq23.rename('2023'),uq25.rename('2025')],axis=1).fillna(0).astype(int);uq['증감']=uq['2025']-uq['2023'];uq.index.name='발신대학정리명'
save(uq.sort_values('증감').reset_index(),'15_sender_identical_rows_sensitivity')
results['decomposition']={'totals':dc[['2023','2025','증감']].sum().to_dict(),'groups':dc.groupby('구분')[['2023','2025','증감']].sum().to_dict('index'),'common_sender_count':int(dc.구분.eq('양년도 기록').sum()),'common_sender_increases':int((dc.구분.eq('양년도 기록')&dc.증감.gt(0)).sum()),'two_sender_decrease':int(dc.loc[['한국외대','숙명여대'],'증감'].sum()),'nonblank_totals':nb.sum().to_dict(),'unique_sensitivity_totals':uq.sum().to_dict()}

# Compact numeric diagnostics and all results.
(P/'cross_results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2,default=scalar))
print(json.dumps(results,ensure_ascii=False,indent=2,default=scalar))
