"""Append section 5.4 and its actual screenshots while preserving the earlier report."""
from pathlib import Path
import argparse
import json
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from lxml import etree

from actualizar_word_sprint3 import inline, media, digest

ROOT = Path(__file__).resolve().parents[1]
CHAPTER = ROOT / 'capitulos/05-implementacion.md'
REPORT = ROOT / 'entrega/FinanZen-Reporte-Actualizado.docx'
STANDALONE = ROOT / 'entrega/FinanZen-Cloud-Architecture-Deployment.docx'
START = '## 5.4. Cloud Architecture Deployment'


def render(document, lines):
    images = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        heading = re.fullmatch(r'(#{2,4}) (.+)', line)
        picture = re.fullmatch(r'!\[([^\]]+)\]\(([^)]+)\)', line)
        if heading:
            document.add_heading(heading[2], level=len(heading[1]))
        elif picture:
            path = (CHAPTER.parent / picture[2]).resolve()
            assert path.is_file(), path
            p = document.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(str(path), width=Inches(6.0))
            caption = document.add_paragraph(picture[1], style='Caption')
            caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
            images.append({'path': path.relative_to(ROOT).as_posix(), 'sha256': digest(path.read_bytes())})
        elif line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                cells = [s.strip() for s in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?', s) for s in cells):
                    rows.append(cells)
                i += 1
            i -= 1
            table = document.add_table(rows=len(rows), cols=len(rows[0]))
            table.style = 'Table Grid'
            for n, values in enumerate(rows):
                for cell, value in zip(table.rows[n].cells, values):
                    inline(cell.paragraphs[0], value, small=True)
                    if n == 0:
                        for run in cell.paragraphs[0].runs:
                            run.bold = True
            document.add_paragraph()
        else:
            text = [line]
            while i + 1 < len(lines) and lines[i + 1].strip() and not lines[i + 1].startswith(('#', '|', '![')):
                i += 1
                text.append(lines[i].strip())
            inline(document.add_paragraph(), ' '.join(text))
        i += 1
    return images


def main(refresh=False):
    source = CHAPTER.read_text(encoding='utf-8').splitlines()
    lines = source[source.index(START):]
    document = Document(REPORT)
    matches = [p for p in document.paragraphs if p.text == START[3:]]
    assert len(matches) <= 1, 'More than one section 5.4 exists.'
    assert not matches or refresh, 'Section 5.4 already exists; use --refresh to update that section only.'
    body = document._element.body
    section_start = list(body).index(matches[0]._p) if matches else len(body) - 1
    old_body = [etree.tostring(x) for x in list(body)[:section_start] if not x.tag.endswith('sectPr')]
    old_media = media(REPORT)
    old_hash = digest(REPORT.read_bytes())
    if matches:
        # This source places 5.4 last. Refuse to remove any later major section.
        after_heading = False
        for paragraph in document.paragraphs:
            if paragraph._p is matches[0]._p:
                after_heading = True
                continue
            if after_heading:
                assert paragraph.style.name not in ('Heading 1', 'Heading 2'), 'A later section must be preserved.'
        for element in list(body)[section_start:]:
            if not element.tag.endswith('sectPr'):
                body.remove(element)
    else:
        document.add_page_break()
    images = render(document, lines)
    remaining = iter(document._element.body)
    for old in old_body:
        assert any(etree.tostring(x) == old for x in remaining), 'An earlier body element changed.'
    candidate = REPORT.with_name(REPORT.stem + '.cloud-candidate.docx')
    document.save(candidate)
    new_media = media(candidate)
    assert all(new_media.get(name) == value for name, value in old_media.items())
    assert all(item['sha256'] in new_media.values() for item in images)
    reopened = Document(candidate)
    assert sum(p.text == START[3:] for p in reopened.paragraphs) == 1
    candidate.replace(REPORT)

    separate = Document()
    separate.styles['Normal'].font.name = 'Calibri'
    separate.styles['Normal'].font.size = Pt(11)
    render(separate, lines)
    separate.save(STANDALONE)
    result = {'source_document_sha256': old_hash, 'updated_document_sha256': digest(REPORT.read_bytes()),
              'original_media_count': len(old_media), 'updated_media_count': len(new_media),
              'earlier_body_elements_preserved': True, 'original_media_preserved_byte_for_byte': True,
              'section': START[3:], 'pictures_inserted': images}
    path = ROOT / 'evidencias/cloud-azure/validacion-word.json'
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'report': REPORT.name, 'cloud_document': STANDALONE.name,
                      'original_images': len(old_media), 'total_images': len(new_media),
                      'new_screenshots': len(images), 'previous_content_preserved': True}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--refresh', action='store_true')
    main(parser.parse_args().refresh)
