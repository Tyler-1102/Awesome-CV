# 코피온 지원용 영문 이력서 작성 메모

## 작성 기준

- 최신 원본: 사용자가 2026-11-11 제공한 국문 PDF(파일명 끝 `(1).pdf`). 자기소개서의 구체적 사례도 반영했다.
- 기존 Awesome-CV 클래스(`awesome-cv.cls`)를 사용하며, 다른 지원처용 이력서와 클래스는 수정하지 않았다.
- 국문 PDF를 사실관계의 기준으로 삼았다. 기존 다른 지원서의 어학 등급, 업무 수치, 자격 준비 이력 등은 가져오지 않았다.

## 구성 의도

1. **Profile:** 심리학 전공, 지속적인 봉사, 영어, 운영 실무를 국제협력 사업 지원 역량으로 연결.
2. **Community Service & Volunteer Experience:** 한솔지역아동센터의 교육 공백 개선, 이화여대 복지관 멘토링, 해외 결연아동과 후원자 간 편지 번역을 강조.
3. **Project Experience & Training:** SSAFY 교육과 기업연계 프로젝트를 구분하여 설명. 수요 파악, 3주 내 1차 배포, 주간 진행 보고, 실사용 검증, 피드백 반영, 결과 발표를 포함.
4. **Professional Experience:** 제조업 경험을 일정 조율, 긴급 상황 대응, 기록 정확성으로 설명. 국제개발협력 유관기관 경력으로 표현하지 않음.
5. **Education & Qualifications:** 학위, 영어 점수의 취득 시점, Python 및 ADsP를 간결하게 표기.

## 최신 파일에서 변경된 내용 반영

- 초기 배포 일정은 이전 파일의 2주가 아니라 **3주**.
- 기업과의 **주 1회 화상회의, 진행상황 보고, 중간발표** 경험을 추가.
- 어학은 최신 국문 자료의 **TOEIC 940 / OPIc Intermediate High**로 표기.

## 제출 전 확인할 부분

- **연락처:** 최신 PDF의 이메일과 전화번호가 가려져 있어 기재하지 않았다. `examples/copion-resume.tex`의 주석 처리된 `\mobile`, `\email`에 정확한 연락처를 넣으면 된다.
- **영문 성명:** 기존 프로젝트에 사용된 `Sanghyeop Lee`를 적용했다. 여권 등 본인이 사용하는 영문 표기와 일치하는지 확인 필요.
- **기관·회사·프로젝트 영문명:** 세미산업은 `Semi Industry Co., Ltd.`, 한솔지역아동센터는 `Hansol Community Child Center`로 번역했다. 이로운의 영문명은 사용자가 지정한 `E-roun`을 적용했다. 기관이 사용하는 공식 영문명이 있으면 교체 가능.
- **프로젝트 날짜:** 별도 프로젝트 시작·종료월이 없어 SSAFY 전체 교육기간 아래 프로젝트 경험을 기술했다. 교육기간 전체가 해당 단일 프로젝트의 수행기간이라는 의미가 아니다.
- **우수상 순위:** 국문 자기소개서의 '전체 2등'만 반영했으며 전국/기수 전체 등 확인되지 않은 범위는 추가하지 않았다.
- **봉사시간:** 각 기관별 139 / 168 / 48시간만 표기했다. 원문의 총 봉사시간은 개별 활동 합계 및 수상 시점과 혼동될 여지가 있어 합산 수치로 쓰지 않았다.
- 예산 집행·정산, KOICA/ODA 사업, 해외사무소 운영, 해외 파견 경력 등 원문에 없는 경험은 추가하지 않았다.
- 코피온 관련성이 상대적으로 낮은 야구동아리, 한국사 자격, 짧은 초기 멘토링, 미취득 학위 이력은 분량상 생략했다.

## 빌드

프로젝트 루트에서 실행:

```sh
mkdir -p tmp/pdfs/copion-build/tex-cache output/pdf
TEXMFCACHE="$PWD/tmp/pdfs/copion-build/tex-cache" TEXMFVAR="$PWD/tmp/pdfs/copion-build/tex-cache" /Library/TeX/texbin/lualatex -interaction=nonstopmode -halt-on-error -output-directory=tmp/pdfs/copion-build examples/copion-resume.tex
cp tmp/pdfs/copion-build/copion-resume.pdf output/pdf/Sanghyeop_Lee_COPION_Resume.pdf
```

LaTeX 원본은 프로젝트의 `awesome-cv.cls`와 설치된 글꼴에 의존한다.
