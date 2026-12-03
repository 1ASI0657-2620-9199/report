"""Render the requested presentation script as an editable Word document."""
from pathlib import Path
import re

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'entrega/Guion-Exposicion-FinanZen-Sin-C4.txt'


def link(paragraph, url):
    node = OxmlElement('w:hyperlink')
    node.set(qn('r:id'), paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True))
    run = OxmlElement('w:r')
    props = OxmlElement('w:rPr')
    style = OxmlElement('w:rStyle'); style.set(qn('w:val'), 'Hyperlink')
    props.append(style); run.append(props)
    text = OxmlElement('w:t'); text.text = url; run.append(text); node.append(run)
    paragraph._p.append(node)


def main():
    document = Document()
    section = document.sections[0]
    section.top_margin = section.bottom_margin = Inches(.65)
    section.left_margin = section.right_margin = Inches(.7)
    normal = document.styles['Normal']
    normal.font.name = 'Calibri'; normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(5)
    for name in ['Title', 'Heading 1', 'Heading 2']:
        document.styles[name].font.color.rgb = RGBColor.from_string('164D3B')
    document.styles['Heading 1'].font.size = Pt(16)
    document.styles['Heading 2'].font.size = Pt(11)
    section.header.paragraphs[0].text = 'FinanZen · Guion de exposición · Pruebas en vivo'
    footer = section.footer.paragraphs[0]
    footer.text = 'Página '
    field = OxmlElement('w:fldSimple');field.set(qn('w:instr'), 'PAGE');footer._p.append(field)
    document.core_properties.author = 'Rodrigo Oblitas'
    document.core_properties.title = 'FinanZen - Guion de exposición y pruebas en vivo'
    lines = SOURCE.read_text(encoding='utf-8').splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if i == 0:
            document.add_heading(line, 0)
        elif line.startswith('BLOQUE '):
            document.add_heading(line, 1)
        elif line.startswith('    '):
            block = []
            while i < len(lines) and lines[i].startswith('    '):
                block.append(lines[i][4:]);i += 1
            i -= 1
            p = document.add_paragraph();p.paragraph_format.keep_together = True
            run = p.add_run('\n'.join(block));run.font.name = 'Consolas';run.font.size = Pt(8.5)
        elif line.startswith('https://'):
            link(document.add_paragraph(), line.strip())
        elif line.isupper() and line.endswith(':'):
            document.add_heading(line, 2)
        elif line.startswith('¿'):
            document.add_paragraph().add_run(line).bold = True
        elif line.startswith('- '):
            document.add_paragraph(line[2:], 'List Bullet')
        elif re.match(r'^\d+\. ', line):
            text = [line]
            while i + 1 < len(lines) and lines[i + 1].startswith('   ') and not lines[i + 1].startswith('    '):
                i += 1;text.append(lines[i].strip())
            document.add_paragraph(' '.join(text))
        else:
            text = [line]
            while i + 1 < len(lines):
                following = lines[i + 1]
                if not following.strip() or following.startswith(('BLOQUE ', '    ', 'https://', '- ', '¿')) or re.match(r'^\d+\. ', following):
                    break
                if following.isupper() and following.endswith(':'):
                    break
                i += 1;text.append(following.strip())
            document.add_paragraph(' '.join(text))
        i += 1
    target = SOURCE.with_suffix('.docx')
    document.save(target)
    print('Generated:', target.name)


if __name__ == '__main__':
    main()
