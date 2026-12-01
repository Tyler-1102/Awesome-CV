import csv,html,json
from pathlib import Path
P=Path(__file__).resolve().parent
r=json.loads((P/'results.json').read_text())
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1400" viewBox="0 0 1600 1400">', '<style>text{font-family:"Apple SD Gothic Neo","Noto Sans CJK KR",sans-serif;fill:#17324d} .muted{fill:#5c6e80}</style>', '<rect width="1600" height="1400" fill="#f2f5f8"/>']
def text(x,y,t,size=22,fill=None,weight=None,anchor=None):
    attrs=f'x="{x}" y="{y}" font-size="{size}"'
    if fill:attrs+=f' fill="{fill}" style="fill:{fill}"'
    if weight:attrs+=f' font-weight="{weight}"'
    if anchor:attrs+=f' text-anchor="{anchor}"'
    parts.append(f'<text {attrs}>{html.escape(str(t))}</text>')
def box(x,y,w,h):parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="white"/>')
def line(x1,y1,x2,y2,color='#dfe6ed',width=1):parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>')
text(65,78,'KF 공개데이터에서 확인한 네 가지 관찰',44,weight=700)
text(65,121,'국제교류·공공외교 사업 면접 준비   ·   2026.11.04 수집',23,fill='#5c6e80')
box(50,160,735,520);box(810,160,740,520);box(50,705,735,540);box(810,705,740,540)
text(80,209,'01  공감과 인지 사이의 간격',28,weight=700)
text(80,248,'2024년 조사 응답자 5,000명 · 비가중 비율',20,fill='#5c6e80')
bars=[('중요하다고 응답',r['survey']['importance_pct'],'#17324d'),('알고 있다고 응답',r['survey']['awareness_pct'],'#158c8a'),('잘 모르지만 중요성 동의',r['survey']['unaware_but_important_pct'],'#df8b42')]
for i,(label,v,c) in enumerate(bars):
    yy=294+i*94;text(80,yy,label,22)
    parts.append(f'<rect x="80" y="{yy+14}" width="550" height="25" rx="5" fill="#eef2f5"/>')
    parts.append(f'<rect x="80" y="{yy+14}" width="{550*v/100}" height="25" rx="5" fill="{c}"/>')
    text(720,yy+36,f'{v:.1f}%',27,c,700,'end')
text(80,603,'세 번째 항목은 같은 응답자의 두 문항을 교차집계.',19,fill='#5c6e80')
text(80,635,'비율 차이를 그대로 참여 의향으로 해석하지 않음.',19,fill='#5c6e80')
text(840,209,'02  온라인 한국학의 연결 범위',28,weight=700)
text(840,248,'글로벌 e-스쿨 · 강의 기록과 수신대학명 종수',20,fill='#5c6e80')
es=[x for x in r['eschool']if x['사업연도']>=2019]
def plot(x,y,w,h,ys,series,maxval):
    for tick in range(0,maxval+1,maxval//4):
        yy=y+h-h*tick/maxval;line(x,yy,x+w,yy);text(x-12,yy+7,tick,17,'#748495',anchor='end')
    for yr in ys:text(x+w*(yr-min(ys))/(max(ys)-min(ys)),y+h+34,yr,18,anchor='middle')
    for label,vals,col in series:
        pts=[(x+w*(yr-min(ys))/(max(ys)-min(ys)),y+h-h*v/maxval)for yr,v in zip(ys,vals)]
        parts.append('<polyline points="'+' '.join(f'{px},{py}'for px,py in pts)+f'" fill="none" stroke="{col}" stroke-width="4"/>')
        for px,py in pts:parts.append(f'<circle cx="{px}" cy="{py}" r="5" fill="{col}"/>')
        px,py=pts[-1];text(px+12,py+7,str(vals[-1]),22,col,700)
plot(900,315,555,230,[x['사업연도']for x in es],[('기록',[x['수신대학별강의기록수']for x in es],'#17324d'),('대학',[x['수신대학명종수']for x in es],'#158c8a')],800)
text(900,290,'● 강의 기록 수',19,'#17324d');text(1130,290,'● 수신대학명 종수',19,'#158c8a')
text(840,614,'2025년 동일 표시행 43개 포함. 학기·회차 정보 없음.',18,fill='#5c6e80')
text(840,644,'기록 수는 수강생 수나 학습 성취도를 뜻하지 않음.',18,fill='#5c6e80')
text(80,756,'03  인적교류의 서로 다른 추이',28,weight=700)
text(80,796,'국가별 연도 열의 원자료 합계 · 집계 단위 추가 확인 필요',18,fill='#5c6e80')
yrs=list(range(2019,2026))
exc=r['exchange_latest']
def vals(label):return[next(x['원자료수치합계']for x in exc if x['사업']==label and x['연도']==y)for y in yrs]
text(140,842,'● 유력인사초청',19,'#17324d');text(383,842,'● 차세대지도자교류',19,'#df8b42')
plot(145,874,525,245,yrs,[('elite',vals('해외유력인사초청'),'#17324d'),('next',vals('해외차세대지도자교류'),'#df8b42')],240)
text(80,1190,'2025년 차세대 합계 204 중 대한민국 항목 53 포함.',18,fill='#5c6e80')
text(80,1220,'대한민국 제외 합계는 151. 고유 해외 인원으로 단정하지 않음.',17,fill='#5c6e80')
text(840,756,'04  국가별 한국학 교육 단계의 구성',28,weight=700)
text(840,796,'2025년 말 기준 운영현황 목록 · 해당 형태 Y 표시 수',19,fill='#5c6e80')
headers=['국가','운영 기록','학사','석사','박사'];xs=[845,1065,1210,1335,1460]
for xx,h in zip(xs,headers):text(xx,860,h,20,weight=700,anchor='start'if h=='국가'else'middle')
line(840,880,1510,880)
cs=list(csv.DictReader((P/'tables/12_academic_country.csv').open(encoding='utf-8-sig')))
for i,country in enumerate(['베트남','태국','인도','독일']):
    row=next(x for x in cs if x['국가']==country);yy=937+i*65
    values=[country,row['운영현황기록수'],row['한국학제공형태학사'],row['한국학제공형태석사'],row['한국학제공형태박사']]
    for j,(xx,v)in enumerate(zip(xs,values)):text(xx,yy,v,25,weight=600,anchor='start'if j==0 else'middle')
    line(840,yy+20,1510,yy+20)
text(840,1190,'한 기관이 여러 교육 형태에 해당할 수 있음.',18,fill='#5c6e80')
text(840,1220,'목록의 0을 해당 국가 전체의 부재나 지원 부족으로 단정하지 않음.',17,fill='#5c6e80')
text(65,1291,'출처: 공공데이터포털 한국국제교류재단 공개 원자료. 수집 시점과 자료 기준연도는 다름.',19,fill='#5c6e80')
text(65,1326,'자료 ID: 15147090 / 15133221 / 15060037 / 15112880 / 15041591',18,fill='#5c6e80')
text(65,1361,'계산·기간·해석의 한계 및 전체 출처는 함께 제공한 분석보고서와 재현표 참조.',18,fill='#5c6e80')
parts.append('</svg>');(P/'분석요약.svg').write_text('\n'.join(parts))
