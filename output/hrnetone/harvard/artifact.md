# Harvard one page resume execution contract

Reference: `/Users/tyler_lee/Developer/GitHub/Awesome-CV/output/hrnetone/harvard/Harvard_2025_Bullet_Template_Original.docx`

Source: https://cdn-careerservices.fas.harvard.edu/wp-content/uploads/sites/161/2025/09/2025-template_bullet.docx

SHA256: `acb7d106b353c2910561e93789a41682536b868bc59c2d885c9aeb5de236ebe4`

Rendered reference: `tmp/pdfs/hrnetone-harvard/reference/page-1.png`. One rendered page; four continuous sections. Section and style audits were run. Style evidence: `tmp/pdfs/hrnetone-harvard/template-style-evidence.json`. No content controls, text boxes, fields, actual footnote/endnote references, or raster images. One VML horizontal line in the header block.

## Page and typography evidence

All sections are Letter portrait, 12240 by 15840 twips. First section margins: top 720, right/left 605, bottom 274, header 1094, footer 720 twips. Following sections: top 1280, right/left 600, bottom 280, header/footer 720. Preserve the exact four section-property elements. The second continuous section has three empty unequal columns, closed immediately by the next section; keep these empty section transitions unchanged. Other sections use one column. No first/odd/even-page variation. No visible headers, footers, or page numbers.

Visible source runs are Calibri, 11 pt through the inherited Normal size. The name uses bold centered runs and 10 twips before. The contact paragraph is centered, 91 twips before. A black 540 pt by 1 pt VML rule is anchored to its existing tiny spacer paragraph; preserve it byte-for-byte inside document XML. Section headings use the source Heading1 paragraph, centered and bold. Organization names are bold on the left, with a right tab for location. Roles are bold, with nonbold dates on a right tab. Source degree row is plain. Bullet paragraph pattern p25 has real numbering, source indents, tabs, and an exact 254 twip line spacing. Skill rows use the source BodyText pattern with a bold label and regular value. No new styles or font sizes are permitted.

## Slot map and permitted operations

Stable locations below use zero-based paragraph ordinals from the original `word/document.xml/w:body` (all 50 source paragraphs are direct body children). `build_harvard_resume.py` retains this original array before cloning.

- p0–p7: name, original rule and spacers, contact. Preserve unchanged except p1 name and p6 contact text. Remove the Harvard email hyperlink content when replacing p6, while preserving the relationship part.
- p8: centered heading component. Clone for Summary, Education and Qualifications, HR Project Experience, Leadership and Activities, Skills and Languages.
- p9: bold organization and regular location component. Clone for university, three employers, NOTAV, and psychology study group.
- p10: degree and graduation component. Replace optional thesis and instructions; use one line for the psychology degree and date.
- p11: plain body paragraph component. Clone for a short summary and labor-law preparation line. It is also the basis of qualification information when not using a bold label.
- p12 and p28: source spacer components. Reuse between sections or employment records without changing their formatting.
- p19: centered Experience heading component; retain with appropriate text.
- p20 and p21: empty section-transition paragraphs. Preserve both unchanged and adjacent at their source functional transition into experience.
- p23/p30: role and dates component. Use p30 for all role/date records.
- p25: source bullet component. Clone for two academy bullets, two manufacturing bullets, one KISTI bullet, three NOTAV bullets, and one leadership bullet. Shorten content rather than shrink type.
- p44/p45: labeled skill-row component. Use for HRM/ADsP credentials and tools/language details. Preserve bold-label/regular-value distinction.
- p48: final empty continuous-section transition paragraph. Preserve unchanged near the end.
- p49 and the body-level sectPr: retain unchanged at the end.
- All remaining placeholder paragraphs, optional high school/study-abroad sections, thesis/coursework prompts, irrelevant laboratory/interests fields, and template writing instructions are intentionally removed. Reuse source components for the content above; do not retain placeholder words.

Content order: centered name and contact, Summary, Education and Qualifications, Experience, HR Project Experience, Leadership and Activities, Skills and Languages. Target one page through selecting relevant content. The user explicitly authorized a one-page adaptation and the earlier suggested short Summary.

## Package preservation and fidelity gates

`reference-package-inventory.json` records every ZIP part with path, size and SHA256. Only `word/document.xml` and `docProps/core.xml` are editable. Every other part, including all relationships, customXml, styles, numbering, font table, theme, settings, note separators, and app/custom metadata, must be retained byte-for-byte. Preserve the source ZIP part set. No digital signatures exist. No new external relationships are needed.

Final checks: unchanged original hash; one rendered page; four identical sectPr elements; unchanged source font-size and font-family definitions and preserved component properties; unchanged VML rule; unchanged preserve-only package parts; no old Harvard name/email or instructional placeholders; correct employment/project dates, HRM July 2026 and OPIc IH October 2026. Render the reference/final image diff into a new directory and inspect the final page. Movement of body text from intentional content replacement is expected; unchanged name/contact typography, rule, section geometry and list formatting remain the visual anchors.
