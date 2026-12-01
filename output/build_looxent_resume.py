from pathlib import Path
from html import escape

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, KeepTogether, HRFlowable

ROOT = Path(__file__).resolve().parent
PDF = ROOT / 'pdf' / 'Sanghyeop_Lee_Looxent_PE_MA_Resume_KR.pdf'
MD = ROOT / 'looxent-pe-ma-resume-ko.md'
FONT = '/System/Library/AssetsV2/com_apple_MobileAsset_Font8/7a0b5c0f3c1d41c4c52a33343496c9c65ad52c50.asset/AssetData/NanumGothic.ttc'
pdfmetrics.registerFont(TTFont('Nanum', FONT, subfontIndex=0))
pdfmetrics.registerFont(TTFont('NanumBold', FONT, subfontIndex=1))
pdfmetrics.registerFontFamily('Nanum', normal='Nanum', bold='NanumBold', italic='Nanum', boldItalic='NanumBold')

INK = colors.HexColor('#25313D')
ACCENT = colors.HexColor('#204D65')
MUTED = colors.HexColor('#5A6670')
LINE = colors.HexColor('#CFD9DF')

styles = {
    'name': ParagraphStyle('name', fontName='NanumBold', fontSize=26, leading=32, textColor=INK, spaceAfter=7),
    'tag': ParagraphStyle('tag', fontName='NanumBold', fontSize=10.2, leading=15, textColor=ACCENT, spaceAfter=6, wordWrap='CJK'),
    'contact': ParagraphStyle('contact', fontName='Nanum', fontSize=9, leading=14, textColor=MUTED, spaceAfter=9),
    'body': ParagraphStyle('body', fontName='Nanum', fontSize=10.1, leading=15.8, textColor=INK, wordWrap='CJK', spaceAfter=5),
    'bullet': ParagraphStyle('bullet', fontName='Nanum', fontSize=10.1, leading=15.8, textColor=INK, wordWrap='CJK', leftIndent=10, firstLineIndent=-10, spaceAfter=5),
    'section': ParagraphStyle('section', fontName='NanumBold', fontSize=13, leading=19, textColor=ACCENT, spaceBefore=12, spaceAfter=5, keepWithNext=True),
    'role': ParagraphStyle('role', fontName='NanumBold', fontSize=11, leading=17, textColor=INK, spaceBefore=6, spaceAfter=2, keepWithNext=True, wordWrap='CJK'),
    'meta': ParagraphStyle('meta', fontName='Nanum', fontSize=9, leading=14, textColor=MUTED, spaceAfter=6, keepWithNext=True, wordWrap='CJK'),
    'case': ParagraphStyle('case', fontName='NanumBold', fontSize=10.2, leading=16, textColor=INK, spaceBefore=6, spaceAfter=4, keepWithNext=True, wordWrap='CJK'),
    'small': ParagraphStyle('small', fontName='Nanum', fontSize=9.4, leading=15, textColor=INK, spaceAfter=4, wordWrap='CJK'),
}

story = []
markdown = []

def para(text, style='body'):
    story.append(Paragraph(escape(text), styles[style]))

def section(text):
    para(text, 'section')
    story.append(HRFlowable(width='100%', thickness=.6, color=LINE, spaceAfter=6))
    markdown.extend(['', '## ' + text, ''])

def role(title, meta):
    para(title, 'role')
    para(meta, 'meta')
    markdown.extend(['### ' + title, '', meta, ''])

def bullet(text):
    para('• ' + text, 'bullet')
    markdown.append('- ' + text)

def body(text, style='body'):
    para(text, style)
    markdown.extend([text, ''])

def case(title, lines):
    para(title, 'case')
    markdown.extend(['', '**' + title + '**', ''])
    for line in lines:
        bullet(line)

para('이상협  |  Sanghyeop Lee', 'name')
para('제조 현장 실무 2년 2개월  ·  데이터 분석·AI 프로젝트  ·  부서 간 실행 조율', 'tag')
para('경기도 용인시  |  010-9927-7285  |  hyeop7285@gmail.com', 'contact')
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT, spaceAfter=10))
markdown.extend(['# 이상협 | Sanghyeop Lee', '',
                 '지원: 룩센트 Experienced Consultant – PE/M&A', '',
                 '제조 현장 실무 2년 2개월 · 데이터 분석·AI 프로젝트 · 부서 간 실행 조율', '',
                 '경기도 용인시 | 010-9927-7285 | hyeop7285@gmail.com', ''])
body('제조업 자재·출하 운영에서 비효율을 발견하고, 관련 부서와 실행 방안을 합의해 개선한 경험이 있습니다. 데이터 분석 프로젝트에서는 지표를 비교·검증하고 결과를 팀의 의사결정으로 연결했습니다. 현장 이해와 분석 역량을 바탕으로 고객사의 개선 과제를 구체화하고 실행하는 컨설턴트로 기여하고자 합니다.')

section('경력 및 주요 성과')
role('세미산업㈜ | 생산 부문 사원 · 자재·출하 운영', '2021.03 - 2023.04  |  연포장재 제조·가공  |  산업기능요원 복무 병행')
body('생산계획에 따른 자재 발주·입고와 완제품 출하를 담당하며 생산관리팀·영업팀·배송팀 및 공급업체와 일정과 우선순위를 조율했습니다.', 'small')

case('01  부서 간 인계 방식 개선으로 공장 외부 이동 횟수 30% 이상 감소', [
    '최종공정팀의 자재 반입과 배송팀의 긴급 제품 회수가 각각 별도로 이뤄지는 비효율을 발견했습니다.',
    '배송팀의 요청 시 긴급 제품을 공장 외부로 전달하고, 배송팀은 가능한 시간에 팔레트 등 자재를 공장 통로에 전달하는 방식을 제안·합의했습니다. 최종공정팀의 외부 이동을 줄이고 배송팀의 긴급 회수 부담도 완화했습니다.',
])
case('02  공급업체·생산팀과 납기 및 우선순위를 조율해 생산 중단 방지', [
    '생산계획 변경으로 다음 날 필수 자재가 부족할 위험을 파악하고, 창고 재고와 생산일정을 대조해 필요한 규격과 수량을 정리했습니다.',
    '공급업체와 기존 발주 건의 납기 순서를 조정해 통상 약 4영업일이 필요한 자재를 해당 건에 한해 1영업일 내 확보했습니다. 생산관리팀에 입고 상황을 공유하고 생산일정을 조율해 지연 없이 생산을 이어갔습니다.',
])
case('03  생산·납품 일정 변경에 대응하는 자재 및 출하 운영', [
    '지관·상자·라벨지·포장원단의 발주와 입고 일정을 관리하고 관련 데이터를 정리했습니다. 생산관리팀·영업팀과 자재 수급 현황을 공유하고 변경된 생산 일정에 맞춰 입고를 조정했습니다.',
    '내수·수출용 완제품의 출하 우선순위를 확인하고 배송팀과 인계 일정을 조율했습니다. 긴급 요청 시 관련 부서에 진행 상황을 공유하며 출하 일정을 조정했습니다.',
])

role('한국과학기술정보연구원(KISTI) | 데이터 구축 담당', '2020.09 - 2020.12  |  콘텐츠큐레이션센터 · 단기 근무')
bullet('논문·국가 R&D 보고서 1,100편 이상의 데이터 정제와 1차 검수를 수행했습니다. 소속기관 등 기관식별 데이터를 구축하고 담당 데이터 전량의 정합성을 확인했습니다.')

role('공터영어 수지성복점 | 학생 관리 및 영어 수업 지도', '2023.12 - 2024.09  |  시간제 근무')
bullet('영어 수업 지도와 학생 관리를 담당하며 수험 준비와 병행했습니다.')
story.append(Spacer(1, 9))
body('경력 전환: 2023.04 - 2025.06 전문자격시험 학습 및 진로 탐색. 2024.06 - 2025.03에는 관세법·무역실무를 학습했습니다. 이후 SSAFY를 수료하며 현장 경험에 데이터 분석과 IT 활용 역량을 더했습니다.', 'small')

story.append(PageBreak())
para('이상협  |  분석 프로젝트 및 역량', 'tag')
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT, spaceAfter=4))
section('데이터 분석 및 문제 구조화 프로젝트')
role('AIRadar | AI 기술 트렌드 및 직업 영향도 분석 서비스', '2026.03 - 2026.04  |  SSAFY 6인 팀 프로젝트  |  데이터 분석·AI 프롬프트 설계')
bullet('뉴스·논문·GitHub 데이터를 활용한 서비스의 분석 지표를 구성했습니다. BigQuery로 GitHub 데이터의 분석 기간을 맞추고 저장소별 관심도와 추가 활용 변수를 검토했습니다.')
bullet('Star 수 중심의 초기 지표에 프로젝트 기여 활동과 이슈 발생 비율을 함께 고려하는 방안을 비교·제안했습니다. 결과를 팀에 공유하고 팀 회의에서 분석 기준 변경이 채택되어 서비스 기획 기준을 구체화했습니다.')
bullet('직업별 핵심 업무를 기준으로 자동화 가능성·업무 변화·사람의 강점·필요 역량을 구조화하고, 정해진 항목과 JSON 형식으로 결과를 생성하는 AI 프롬프트를 설계했습니다.')

role('무역 거래데이터 분석 | 품목 간 선후행 관계 탐색 및 실적 예측', '2025.11 - 2025.12  |  제3회 국민대학교 AI빅데이터 분석 경진대회 · 4인 팀')
bullet('100개 수입 품목의 월별 데이터를 Python·Pandas로 집계하고, 품목 간 1~8개월 시차별 상관관계를 비교해 설정 기준에 따른 공행성 후보 쌍 3,539개를 도출했습니다.')
bullet('LightGBM 회귀 모델로 다음 달 무역 실적을 예측하고, 후보 쌍과 예측값을 결합한 제출 데이터를 생성했습니다. 팀 성과로 데이콘 리더보드 상위 20% 이내를 기록했습니다.')

section('학력 및 교육')
role('삼성청년SW·AI아카데미(SSAFY) | Python 트랙 수료', '2025.07 - 2026.06  |  총 1,628시간')
bullet('총 4회의 IT 서비스 개발 프로젝트에서 전공이 다른 팀원들과 협업하며 데이터 분석·서비스 기획 보고서 작성 역량을 쌓았습니다.')
bullet('SSAFY 기업연계 자율 프로젝트 우수상 수상 (삼성전자, 2026.05).')
role('아주대학교 | 심리학 학사', '2018.03 - 2021.02  |  편입·졸업  |  학점 3.55 / 4.5')

section('분석 도구 · 자격 · 언어')
body('분석 도구: Python·Pandas(전처리·집계), BigQuery·SQL(프로젝트 데이터 분석), LightGBM(회귀 예측), Jupyter Notebook', 'small')
body('자격: 데이터분석준전문가(ADsP), 2023.03', 'small')
body('언어: 한국어 모국어 · TOEIC 940(2024.12) · OPIc IH(2026.10)', 'small')

section('추가 활동 및 지원 동기')
body('한솔지역아동센터 영어 멘토링(2023.07 - 2025.06): 아동 3명을 대상으로 주 1회 학습을 지원하고 사회복지사·담당자와 협업했습니다. 총 139시간 활동했습니다.', 'small')

story.append(Spacer(1, 5))
body('현장에서 개선안이 효과를 내려면 데이터뿐 아니라 부서별 업무와 제약을 함께 이해해야 한다는 점을 배웠습니다. 이 경험을 기업 성장과 가치 개선의 문제로 넓히고 싶습니다. 룩센트에서 현업의 상황을 정확히 파악하고, 분석 근거를 정리하며, 관계자와 실행 방안을 구체화하는 역할부터 기여하겠습니다.', 'small')

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(.4)
    canvas.line(43, 35, A4[0]-43, 35)
    canvas.setFillColor(MUTED)
    canvas.setFont('Nanum', 8)
    canvas.drawString(43, 22, '이상협 | 룩센트 Experienced Consultant – PE/M&A 지원')
    canvas.drawRightString(A4[0]-43, 22, f'{doc.page} / 2')
    canvas.restoreState()

PDF.parent.mkdir(parents=True, exist_ok=True)
doc = SimpleDocTemplate(str(PDF), pagesize=A4, rightMargin=43, leftMargin=43,
                        topMargin=37, bottomMargin=46,
                        title='이상협 | 룩센트 Experienced Consultant – PE/M&A',
                        author='Sanghyeop Lee', subject='제조 현장 경험, 운영 개선 및 데이터 분석')
doc.build(story, onFirstPage=footer, onLaterPages=footer)
MD.write_text('\n'.join(markdown) + '\n', encoding='utf-8')
print(PDF)
print(MD)
