from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
STEM = 'Sanghyeop_Lee_HRnetOne_HR_Admin_Resume'
ROOT.mkdir(parents=True, exist_ok=True)
doc = Document()
sec = doc.sections[0]
sec.page_width = Inches(8.5)
sec.page_height = Inches(11)
sec.top_margin = Inches(0.58)
sec.bottom_margin = Inches(0.58)
sec.left_margin = Inches(0.72)
sec.right_margin = Inches(0.72)
sec.header_distance = Inches(0.22)
sec.footer_distance = Inches(0.25)

for name in ('Normal', 'Title', 'Subtitle', 'Heading 1', 'Heading 2', 'List Bullet'):
    style = doc.styles[name]
    style.font.name = 'Calibri'
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.font.size = Pt(11)
    style.paragraph_format.widow_control = True
    style.paragraph_format.line_spacing = 1.04
    style.paragraph_format.space_after = Pt(4)
    rpr = style.element.get_or_add_rPr()
    for color in rpr.findall(qn('w:color')):
        for attr in ('themeColor', 'themeTint', 'themeShade'):
            color.attrib.pop(qn('w:' + attr), None)

doc.styles['Title'].font.size = Pt(24)
doc.styles['Title'].font.bold = True
doc.styles['Title'].paragraph_format.space_after = Pt(2)
doc.styles['Subtitle'].font.size = Pt(11)
doc.styles['Subtitle'].font.italic = False
doc.styles['Subtitle'].paragraph_format.space_after = Pt(3)
doc.styles['Heading 1'].font.size = Pt(12)
doc.styles['Heading 1'].font.bold = True
doc.styles['Heading 1'].paragraph_format.space_before = Pt(11)
doc.styles['Heading 1'].paragraph_format.space_after = Pt(5)
doc.styles['Heading 1'].paragraph_format.keep_with_next = True
doc.styles['Heading 2'].font.size = Pt(11)
doc.styles['Heading 2'].font.bold = True
doc.styles['Heading 2'].paragraph_format.space_before = Pt(6)
doc.styles['Heading 2'].paragraph_format.space_after = Pt(1)
doc.styles['Heading 2'].paragraph_format.keep_with_next = True
bullet = doc.styles['List Bullet'].paragraph_format
bullet.left_indent = Inches(0.14)
bullet.first_line_indent = Inches(-0.14)
bullet.space_after = Pt(4)

meta_style = doc.styles.add_style('Resume Metadata', WD_STYLE_TYPE.PARAGRAPH)
meta_style.base_style = doc.styles['Normal']
meta_style.font.size = Pt(10)
meta_style.paragraph_format.space_after = Pt(4)
meta_style.paragraph_format.keep_with_next = True

# Remove the colored title rule inherited from the bundled base template.
for border in list(doc.styles.element.iter(qn('w:pBdr'))):
    border.getparent().remove(border)

markdown = []


def p(text, style=None):
    result = doc.add_paragraph(text, style)
    markdown.append(text)
    return result


def heading(text):
    markdown.extend(['', '## ' + text, ''])
    return doc.add_paragraph(text, 'Heading 1')


def entry(organization, role, dates):
    para = doc.add_paragraph(organization, 'Heading 2')
    para.paragraph_format.tab_stops.add_tab_stop(Inches(7.06), WD_TAB_ALIGNMENT.RIGHT)
    run = para.add_run('\t' + dates)
    run.bold = False
    run.font.size = Pt(10)
    doc.add_paragraph(role, 'Resume Metadata')
    markdown.extend(['', '### ' + organization, f'{role} | {dates}', ''])


def item(text):
    doc.add_paragraph(text, 'List Bullet')
    markdown.append('- ' + text)


def labeled(label, value):
    para = doc.add_paragraph()
    para.paragraph_format.space_after = Pt(3)
    para.add_run(label + ' ').bold = True
    para.add_run(value)
    markdown.append(label + ' ' + value)


def hyperlink(para, text, url):
    rel = para.part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
    link = OxmlElement('w:hyperlink')
    link.set(qn('r:id'), rel)
    run = OxmlElement('w:r')
    rpr = OxmlElement('w:rPr')
    color = OxmlElement('w:color')
    color.set(qn('w:val'), '000000')
    rpr.append(color)
    size = OxmlElement('w:sz')
    size.set(qn('w:val'), '20')
    rpr.append(size)
    run.append(rpr)
    t = OxmlElement('w:t')
    t.text = text
    run.append(t)
    link.append(run)
    para._p.append(link)


p('Sanghyeop Lee', 'Title')
p('Application for HR and Admin Specialist at HRnet One', 'Subtitle')
contact = p('Yongin, South Korea  |  +82 10-9927-7285  |  hyeop7285@gmail.com')
for r in contact.runs:
    r.font.size = Pt(10)
contact.paragraph_format.space_after = Pt(5)

heading('Profile')
p('Psychology graduate with over two years of operations experience and an HRM Expert certification. Experienced in record keeping, supplier coordination, student support, and event organization. Developed NOTAV, a training project applying Korean labor-law concepts to attendance and estimated pay. Seeking to support recruitment administration, employee records, and office operations at HRnet One.')

heading('Professional Experience')
entry('Gongteo English', 'Part-time English Instructor and Student Support', 'Dec 2023 – Sep 2024')
item('Worked alongside the academy director to teach and support approximately 30 students; maintained attendance, learning progress, and assessment records in Excel and the academy system.')
item('Provided individual feedback and shared progress with parents, explaining each student’s learning needs and goals clearly.')
item('Organized monthly academy events and checked textbook inventory weekly, keeping stock records up to date.')

entry('Semi Industry Co Ltd', 'Production Staff — Materials and Shipment Operations', 'Mar 2021 – Apr 2023')
item('Coordinated material orders and delivery schedules with two suppliers and shared changes with production planning, sales, and delivery teams.')
item('Maintained purchasing, receiving, and inventory records; checked received quantities against delivery notes and forwarded verified records to management.')
item('Resolved an urgent material shortage by coordinating supplier delivery within one business day instead of the usual four and agreeing a revised production sequence with production planning, helping prevent a production stoppage.')

entry('Korea Institute of Science and Technology Information', 'Data Curation Assistant — Temporary Role', 'Sep 2020 – Dec 2020')
item('Extracted and processed text from approximately 1,100 research papers and curated national R&D report data for structured datasets.')
item('Built institutional identification records and checked all assigned data for omissions, inconsistent institution names, and formatting errors.')

heading('HR Qualifications')
labeled('HRM Expert certification', 'Korea Certified Public Labor Attorneys Association | Jul 2026')
labeled('Korean labor-law studies', 'Independent preparation for the Certified Public Labor Attorney examination | Sep 2024 – May 2025')
p('Studied employment contracts, wages, working hours, disciplinary action, dismissal, and labor relations. Applied this foundation in the NOTAV training project described on the following page.')

heading('Tools and Languages')
labeled('Tools', 'Excel for attendance, assessment, and inventory records; Word; PowerPoint; in-house ERP; Python for data processing; Notion and Jira.')
labeled('Languages', 'Korean native; English TOEIC 940 (Dec 2024) and OPIc Intermediate High (Oct 2026).')

page_two = heading('Relevant Project Experience')
page_two.paragraph_format.page_break_before = True
entry('NOTAV Labor Management Service', 'SSAFY Training Project — Two-person Team', 'Nov 2025 – Dec 2025')
item('Developed a service connecting part-time workers’ employment terms, schedules, and attendance to estimated pay and labor-entitlement checks; implemented the core workflows, reviewed rules, built tests, and presented the project.')
item('Reviewed labor legislation and HR materials and converted eligibility conditions across six areas into structured rules, including minimum wages, weekly holiday pay, night and holiday premiums, annual leave, and severance pay.')
item('Connected employment details to five attendance statuses so changes in actual attendance would update estimated wages and entitlement results. Kept weekly holiday-pay rules in a separate policy file to make revisions easier to manage.')
item('Built 21 automated tests across weekly holiday pay, annual leave, severance pay, and working hours, checking cases involving low weekly hours, absences, small workplaces, and short periods of employment.')
repo = doc.add_paragraph()
repo.paragraph_format.space_after = Pt(5)
hyperlink(repo, 'Project repository: github.com/Hyeongnnin/moonsong', 'https://github.com/Hyeongnnin/moonsong')
markdown.append('Project repository: https://github.com/Hyeongnnin/moonsong')

entry('E-roun Child Cognitive Training Platform', 'SSAFY Industry-sponsored Project — Frontend Lead and Presenter', 'Apr 2026 – May 2026')
item('Worked in a six-person team to develop an app and counselor dashboard covering training schedules, completion records, and participant results.')
item('Incorporated feedback from child users and counselors into the workflow and presented the team’s final results. The team received an SSAFY Excellence Award from Samsung Electronics in May 2026.')

heading('Leadership and Community Activities')
entry('Psychology Research Study Group at Ajou University', 'Member and Vice President', 'Mar 2018 – Dec 2019')
item('Planned and ran regular seminars, new-member orientation, and alumni discussions. Organized a two-month foreign-language study group with four peers and led one of two research-paper projects.')

entry('Hansol Community Child Center', 'Volunteer English Mentor — 139 Hours', 'Jul 2023 – Jun 2025')
item('Provided weekly English mentoring for three children and worked with center staff on learning progress. Helped introduce digital study tools using the center’s existing computers.')

entry('ChildFund Korea', 'Volunteer English-to-Korean Translator', 'Jun 2016 – Dec 2016')
item('Translated 96 handwritten letters from sponsored children overseas into Korean for their sponsors.')

heading('Education and Training')
entry('Samsung SW and AI Academy for Youth', 'Python Track — Completed 1,628 Hours and Four Team Projects', 'Jul 2025 – Jun 2026')
p('Training in Python, data processing, web development, and AI tools.')
entry('Ajou University', 'Bachelor’s Degree in Psychology — GPA 3.55 out of 4.50', 'Mar 2018 – Feb 2021')
labeled('Additional certification', 'Advanced Data Analytics Semi-Professional (ADsP) | Mar 2023')

footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
doc.styles['Footer'].font.name = 'Calibri'
doc.styles['Footer'].font.size = Pt(9)
doc.styles['Footer'].font.color.rgb = RGBColor(0, 0, 0)
r = footer.add_run('Sanghyeop Lee  |  ')
r.font.size = Pt(9)
r.font.color.rgb = RGBColor(0, 0, 0)
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'), 'PAGE')
footer._p.append(field)

doc.core_properties.author = 'Sanghyeop Lee'
doc.core_properties.title = 'Sanghyeop Lee HR and Admin Specialist Resume'
doc.core_properties.subject = 'Application to HRnet One'
doc.core_properties.keywords = 'HR administration, office operations, employee records, recruitment support'
doc.core_properties.comments = ''
path = ROOT / (STEM + '.docx')
doc.save(path)
(ROOT / (STEM + '.md')).write_text('\n\n'.join(markdown) + '\n', encoding='utf-8')
print(path)
print('Words:', sum(len(x.split()) for x in markdown))
