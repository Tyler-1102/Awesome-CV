"""Additional KF analysis: museum partner functions and policy topic evolution.

Uses the preserved public source files; writes only separate derived outputs.
No surveys or e-School data are used in the main results.
"""
from pathlib import Path
import json,re
import pandas as pd

P=Path(__file__).resolve().parent;O=P/'partner_topic_tables';O.mkdir(exist_ok=True)
def read(id):return pd.read_csv(P/'raw'/f'{id}_utf8.csv',dtype=str,keep_default_na=False)
def save(d,name):d.to_csv(O/f'{name}.csv',index=False,encoding='utf-8-sig')
def norm(x):return re.sub(r'[^a-z0-9가-힣]','',x.casefold())
results={}

# 1. Join museum names to project participation, keeping historical programme
# renamings in the audit but consolidating them into functional categories.
museum=read('15003452');rel=read('15133237')
valid_year=rel.연도.str.fullmatch(r'20\d{2}')
valid_role=rel.참여유형.isin(['수혜기관','파트너기관'])
r=rel[valid_year&valid_role].drop_duplicates().copy();r['기관키']=r.기관명.map(norm)
save(rel[~valid_year], '00_participation_invalid_year_rows')
function_map={
 '해외박물관 한국전시 지원':'전시·문화행사',
 '전략지역 문화예술행사 개최':'전시·문화행사',
 'KF 글로벌 챌린저':'전문가연수·인재교류',
 '해외박물관 한국전문가 육성':'전문가연수·인재교류',
 '해외박물관 큐레이터 파견':'전문가연수·인재교류',
 '한국전문기금큐레이터직 설치':'현지 전문직 기반',
 '한국지식정보지원':'한국 관련 자료 지원',
}
# Museum anchors match the explicit English names in the museum source. Case,
# spacing and punctuation are the only normalized features; no fuzzy join.
anchors={
 '메트로폴리탄박물관':'The Metropolitan Museum of Art',
 '보스턴미술관':'Museum of Fine Arts, Boston',
 '스미스소니언 국립아시아미술관':'Smithsonian Institution, National Museum of Asian Art (NMAA)',
 '필라델피아미술관':'Philadelphia Museum of Art',
 '클리블랜드미술관':'The Cleveland Museum of Art',
}
joined=[];summary=[]
for label,english in anchors.items():
    key=norm(english);ms= museum[museum['수혜기관명(영문)'].map(norm).eq(key)]
    assert len(ms),english
    t=r[r.기관키.eq(key)].copy();assert len(t),english
    t['기관표시명']=label;t['기능분류']=t.세사업명.map(function_map).fillna('기타')
    joined.append(t.drop(columns='기관키'))
    summary.append({'박물관':label,'영문연결키':english,'박물관사업파일_기록수':len(ms),'참여기관파일_기록수':len(t),'참여파일최초연도':t.연도.min(),'참여파일최종연도':t.연도.max(),'역대세사업명종수':t.세사업명.nunique(),'정리한기능종수':t.기능분류.nunique(),'기능':'; '.join(sorted(t.기능분류.unique()))})
joined=pd.concat(joined,ignore_index=True)
save(joined,'01_museum_join_records');save(pd.DataFrame(summary),'02_museum_functions')
save(joined.groupby(['기관표시명','연도','기능분류']).size().reset_index(name='기록수'),'03_museum_function_year')
results['museum']={'raw_participation_rows':len(rel),'valid_year_and_role_rows_before_dedup':int((valid_year&valid_role).sum()),'valid_rows_after_dedup':len(r),'invalid_year_rows':int((~valid_year).sum()),'anchors':summary}

# 2. Titles containing explicitly defined technology-related words. No attempt
# to label unmentioned topics, estimate funding, or count unique projects.
ENGLISH=r'\b(?:AI|artificial intelligence|cyber\w*|technolog\w*|tech|semiconductors?|supply\s+chains?|critical\s+minerals?|quantum|digital|ICT)\b'
KOREAN=r'인공지능|사이버|기술|반도체|공급망|핵심광물|디지털|양자'
en=re.compile(ENGLISH,re.I);ko=re.compile(KOREAN)
def phase(y):return '2019~2021'if '2019'<=y<='2021'else'2023~2025'if '2023'<=y<='2025'else'2022'
us=read('15083941');nonus=read('15003442');nonus=nonus[nonus.국가.ne('미국')&nonus.사업연도.between('2019','2025')].copy()
us['자료구분']='한미미래비전';nonus['자료구분']='해외정책연구_미국제외'
us=us.rename(columns={'사업국가':'국가','사업기관명':'기관명'});nonus=nonus.rename(columns={'연구기관명':'기관명'})
allpolicy=pd.concat([us,nonus],ignore_index=True)
allpolicy['분석기간']=allpolicy.사업연도.map(phase)
allpolicy['영문키워드']=allpolicy.사업명.map(lambda x:bool(en.search(x)))
allpolicy['기술키워드']=allpolicy.사업명.map(lambda x:bool(en.search(x)or ko.search(x)))
allpolicy['일치한표현']=allpolicy.사업명.map(lambda x:'; '.join([m.group(0)for m in en.finditer(x)]+[m.group(0)for m in ko.finditer(x)]))
save(allpolicy,'04_policy_title_coding')
save(allpolicy[allpolicy.기술키워드],'05_policy_keyword_matches')
phase_summary=allpolicy.groupby(['자료구분','분석기간'],as_index=False).agg(전체기록=('사업명','size'),기술단어포함=('기술키워드','sum'),영문단어만=('영문키워드','sum'))
phase_summary['기술단어포함비율']=phase_summary.기술단어포함/phase_summary.전체기록
save(phase_summary,'06_policy_topic_period')
annual=allpolicy.groupby(['자료구분','사업연도'],as_index=False).agg(전체기록=('사업명','size'),기술단어포함=('기술키워드','sum'))
annual['기술단어포함비율']=annual.기술단어포함/annual.전체기록
save(annual,'07_policy_topic_annual')
results['policy']={'english_pattern':ENGLISH,'korean_pattern':KOREAN,'periods':phase_summary.to_dict('records'),'annual':annual.to_dict('records')}

# 3. Check whether the topic pattern persists among a conservative set of
# identifiable recurring institutional families. University subunits and joint
# CSIS-USC recipients are not folded into single entities in this panel.
rules={
 'CSIS':r'CSIS|Center for Strategic and International Studies|국제전략문제연구소|전략국제문제연구소',
 'NBR':r'National Bureau of Asian Research|\bNBR\b|아시아정책연구소',
 'CNAS':r'Center for a New American Security|CNAS|신미국안보센터',
 'Brookings':r'Brookings|브루킹스',
 'Atlantic Council':r'Atlantic Council|애틀랜틱카운슬',
 'Carnegie Endowment':r'Carnegie Endowment|카네기국제평화기금',
 'Wilson Center':r'Woodrow Wilson|우드로윌슨',
 'RAND':r'\bRAND\b|랜드연구소',
 'Stimson':r'Stimson|스팀슨',
 'Korea Society':r'Korea Society|코리아소사이어티',
 'NCAFP':r'NCAFP|National Committee on American Foreign Policy|전미외교정책협의회',
 'Chicago Council':r'Chicago Council|CCGA|시카고카운슬',
 'Mansfield Foundation':r'Mansfield|맨스필드|모린앤마이크',
 'German Marshall Fund':r'German Marshall Fund',
 'Asia Society family':r'Asia Society|아시아 소사이어티',
}
def institution(x):
    if ('CSIS'in x or 'Center for Strategic and International Studies'in x)and('USC'in x or 'University of Southern California'in x):return '별도 공동기관'
    hits=[k for k,v in rules.items()if re.search(v,x,re.I)]
    assert len(hits)<=1,(x,hits)
    return hits[0]if hits else'미정규화'
us=allpolicy[allpolicy.자료구분.eq('한미미래비전')].copy();us['기관정리명']=us.기관명.map(institution)
save(us[['기관명','기관정리명']].drop_duplicates().sort_values(['기관정리명','기관명']),'08_policy_institution_aliases')
keep=[];panel_rows=[]
for name,t in us[~us.기관정리명.isin(['미정규화','별도 공동기관'])].groupby('기관정리명'):
    early=t[t.분석기간.eq('2019~2021')];late=t[t.분석기간.eq('2023~2025')]
    if not(len(early)and len(late)):continue
    keep.append(name)
    panel_rows.append({'기관정리명':name,'초기기록':len(early),'초기기술키워드':int(early.기술키워드.sum()),'초기비율':early.기술키워드.mean(),'후기기록':len(late),'후기기술키워드':int(late.기술키워드.sum()),'후기비율':late.기술키워드.mean()})
panel=pd.DataFrame(panel_rows)
save(panel,'09_recurring_partner_panel')
save(us[us.기관정리명.isin(keep)],'10_recurring_partner_records')
early_n=int(panel.초기기록.sum());late_n=int(panel.후기기록.sum());early_k=int(panel.초기기술키워드.sum());late_k=int(panel.후기기술키워드.sum())
results['recurring_partners']={'institution_families':len(panel),'early_n':early_n,'early_keyword':early_k,'late_n':late_n,'late_keyword':late_k,'early_pooled_share':early_k/early_n,'late_pooled_share':late_k/late_n,'early_equal_institution_mean':panel.초기비율.mean(),'late_equal_institution_mean':panel.후기비율.mean(),'institutions_with_increase':int(panel.후기비율.gt(panel.초기비율).sum()),'panel':panel.to_dict('records')}

# Additional qualitative examples: do not turn selected cases into prevalence
# estimates or infer changes from six 2024 records.
citizen=read('15147096')
cases=citizen[(citizen.활동연도.eq('2024'))&citizen.팀명.isin(['타악그룹 언락','Baobab 바오밥','하쿠나 마타타'])]
save(cases,'11_citizen_capacity_examples')
results['citizen_case_count']=len(cases)
(P/'partner_topic_results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
print(json.dumps(results,ensure_ascii=False,indent=2))
