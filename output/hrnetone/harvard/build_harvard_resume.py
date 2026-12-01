from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json

from lxml import etree


ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT / 'Harvard_2025_Bullet_Template_Original.docx'
FINAL = ROOT / 'Sanghyeop_Lee_HRnetOne_Harvard_Resume.docx'
EXPECTED_HASH = 'acb7d106b353c2910561e93789a41682536b868bc59c2d885c9aeb5de236ebe4'
assert sha256(REFERENCE.read_bytes()).hexdigest() == EXPECTED_HASH
assert (ROOT / 'artifact.md').exists()

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}
XML = 'http://www.w3.org/XML/1998/namespace'


def w(name):
    return '{' + W + '}' + name


with ZipFile(REFERENCE) as z:
    parts = {name: z.read(name) for name in z.namelist()}
    infos = z.infolist()

inventory = [{'path': name, 'bytes': len(data), 'sha256': sha256(data).hexdigest(),
              'classification': 'editable' if name in ('word/document.xml', 'docProps/core.xml') else 'preserve-only'}
             for name, data in parts.items()]
(ROOT / 'reference-package-inventory.json').write_text(json.dumps(inventory, indent=2) + '\n')

root = etree.fromstring(parts['word/document.xml'])
body = root.find(w('body'))
source = list(body.findall(w('p')))
assert len(source) == 50
sections_before = [etree.tostring(s) for s in root.findall('.//' + w('sectPr'))]
rule_before = etree.tostring(root.find('.//' + w('pict')))
section = deepcopy(body.find(w('sectPr')))
story = []
plain = []


def run_properties(index, bold=None):
    # Copy font and other run properties from a real source run.
    src = source[index].find(w('r'))
    props = deepcopy(src.find(w('rPr'))) if src is not None and src.find(w('rPr')) is not None else etree.Element(w('rPr'))
    if bold is not None:
        for node in list(props.findall(w('b'))):
            props.remove(node)
        b = etree.SubElement(props, w('b'))
        b.set(w('val'), '1' if bold else '0')
    return props


def add_run(paragraph, text, props):
    r = etree.SubElement(paragraph, w('r'))
    r.append(deepcopy(props))
    for i, piece in enumerate(text.split('\t')):
        if i:
            etree.SubElement(r, w('tab'))
        t = etree.SubElement(r, w('t'))
        t.set('{' + XML + '}space', 'preserve')
        t.text = piece


def component(index, segments=None):
    paragraph = deepcopy(source[index])
    if segments is not None:
        for node in list(paragraph):
            if node.tag != w('pPr'):
                paragraph.remove(node)
        for text, bold in segments:
            add_run(paragraph, text, run_properties(index, bold))
        plain.append(''.join(text for text, _ in segments))
    story.append(paragraph)
    return paragraph


def text(index, value):
    return component(index, [(value, None)])


def heading(value):
    return text(8, value)


def organization(value, location):
    return component(9, [(value, True), ('\t' + location, False)])


def role(value, dates):
    return component(30, [(value, True), ('\t' + dates, False)])


def bullet(value):
    return text(25, value)


def labeled(label, value):
    return component(44, [(label + ': ', True), (value, False)])


for i in range(8):
    if i == 1:
        component(i, [('Sanghyeop Lee', True)])
    elif i == 6:
        text(i, 'Yongin, South Korea • hyeop7285@gmail.com • +82 10-9927-7285')
    else:
        component(i)

heading('Summary')
text(11, 'Psychology graduate and HRM Expert certificate holder with over two years of operations experience. Combines accurate records, supplier coordination, and event support with labor-law study and the NOTAV training project.')
component(12)

heading('Education and Qualifications')
organization('Ajou University', 'Suwon, KR')
component(10, [('Bachelor’s Degree in Psychology; GPA 3.55/4.50', False), ('\tFeb 2021', False)])
labeled('Certifications', 'HRM Expert, Korea Certified Public Labor Attorneys Association (Jul 2026); ADsP (Mar 2023)')
text(11, 'Korean labor-law studies: Certified Public Labor Attorney examination preparation, Sep 2024 – May 2025.')
component(12)

text(19, 'Experience')
component(20)
component(21)
organization('Gongteo English', 'Yongin, KR')
role('Part-time English Instructor', 'Dec 2023 – Sep 2024')
bullet('Maintained attendance, progress, and assessment records for approximately 30 students in Excel and the academy system; provided individual feedback and shared progress with parents.')
bullet('Organized monthly academy events and checked textbook inventory weekly, keeping stock records current.')
component(28)

organization('Semi Industry Co., Ltd.', 'Hwaseong, KR')
role('Production Staff — Materials and Shipment Operations', 'Mar 2021 – Apr 2023')
bullet('Coordinated material orders and delivery dates with two suppliers and internal teams; maintained purchasing, receiving, and inventory records and checked deliveries against delivery notes.')
bullet('Resolved an urgent shortage by coordinating supplier delivery within one business day instead of four and aligning production priorities, helping prevent a production stoppage.')
component(28)

organization('Korea Institute of Science and Technology Information', 'Daejeon, KR')
role('Data Curation Assistant — Temporary Role', 'Sep 2020 – Dec 2020')
bullet('Processed text from approximately 1,100 research papers and curated R&D report data; checked all assigned records for missing data, inconsistent institution names, and formatting errors.')
component(28)

heading('HR Project Experience')
organization('NOTAV Labor Management Service', 'SSAFY')
role('Two-person Training Project', 'Nov 2025 – Dec 2025')
bullet('Developed employment, scheduling, attendance, estimated-pay, and entitlement workflows for part-time workers, translating labor-law research into structured rules across six areas.')
bullet('Connected employment terms with five attendance categories so recorded changes updated estimated wages and entitlement results.')
bullet('Built 21 automated tests covering weekly holiday pay, annual leave, severance pay, and working hours; kept weekly holiday-pay rules separate to support revisions.')
component(28)

heading('Leadership and Activities')
organization('Psychology Research Study Group, Ajou University', 'Suwon, KR')
role('Member and Vice President', 'Mar 2018 – Dec 2019')
bullet('Organized seminars, new-member orientation, alumni discussions, and a two-month foreign-language study group with four peers.')
component(28)

heading('Skills and Languages')
labeled('Tools', 'Excel (record management), Word, PowerPoint, in-house ERP, Python, Notion, Jira')
labeled('Languages', 'Korean (native); English: TOEIC 940 (Dec 2024), OPIc Intermediate High (Oct 2026)')
labeled('Training', 'SSAFY Python/AI track, 1,628 hours (Jul 2025 – Jun 2026); SSAFY Excellence Award (May 2026)')
component(48)
component(49)

for child in list(body):
    body.remove(child)
for paragraph in story:
    body.append(paragraph)
body.append(section)

assert [etree.tostring(s) for s in root.findall('.//' + w('sectPr'))] == sections_before
assert etree.tostring(root.find('.//' + w('pict'))) == rule_before
parts['word/document.xml'] = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)

core = etree.fromstring(parts['docProps/core.xml'])
core_ns = {'dc': 'http://purl.org/dc/elements/1.1/'}
for key, value in [('creator', 'Sanghyeop Lee'), ('title', 'Sanghyeop Lee HRnet One Resume'), ('subject', 'HR and Admin Specialist application')]:
    element = core.find('dc:' + key, core_ns)
    if element is None:
        element = etree.SubElement(core, '{' + core_ns['dc'] + '}' + key)
    element.text = value
parts['docProps/core.xml'] = etree.tostring(core, xml_declaration=True, encoding='UTF-8', standalone=True)

with ZipFile(FINAL, 'w') as out:
    for info in infos:
        out.writestr(info, parts[info.filename])

with ZipFile(REFERENCE) as a, ZipFile(FINAL) as b:
    assert a.namelist() == b.namelist()
    changed = [n for n in a.namelist() if a.read(n) != b.read(n)]
    assert set(changed) == {'word/document.xml', 'docProps/core.xml'}

assert sha256(REFERENCE.read_bytes()).hexdigest() == EXPECTED_HASH
(ROOT / 'Sanghyeop_Lee_HRnetOne_Harvard_Resume.md').write_text('\n\n'.join(plain) + '\n', encoding='utf-8')
(ROOT / 'fidelity-check.json').write_text(json.dumps({'original_sha256': EXPECTED_HASH, 'changed_parts': changed, 'preserved_parts': len(parts)-2, 'identical_section_properties': len(sections_before), 'original_rule_preserved': True}, indent=2) + '\n')
print(FINAL)
print('Words:', len(' '.join(plain).split()))
print('Preserved all other package parts, all four section properties, and the original horizontal rule.')
