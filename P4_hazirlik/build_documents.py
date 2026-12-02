"""Build the two new planning documents; does not edit P3."""
from pathlib import Path
import json
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from native_math import add_equation

ROOT=Path(__file__).resolve().parent
EQ_NAMES={v:k for k,v in json.loads((ROOT/'equation_tex.json').read_text()).items()}


def link(p,label,url):
    h=OxmlElement('w:hyperlink');h.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
    r=OxmlElement('w:r');pr=OxmlElement('w:rPr')
    f=OxmlElement('w:rFonts');f.set(qn('w:ascii'),'Times New Roman');f.set(qn('w:hAnsi'),'Times New Roman');pr.append(f)
    c=OxmlElement('w:color');c.set(qn('w:val'),'1F4E79');pr.append(c)
    u=OxmlElement('w:u');u.set(qn('w:val'),'single');pr.append(u)
    r.append(pr);t=OxmlElement('w:t');t.text=label;r.append(t);h.append(r);p._p.append(h)


def inline(p,text):
    pos=0
    for m in re.finditer(r'\[([^\]]+)\]\((https?://[^)]+)\)',text):
        p.add_run(text[pos:m.start()]);link(p,m.group(1),m.group(2));pos=m.end()
    p.add_run(text[pos:])


def setup(doc):
    sec=doc.sections[0];sec.page_width=Inches(8.5);sec.page_height=Inches(11)
    sec.left_margin=sec.right_margin=sec.top_margin=sec.bottom_margin=Inches(1)
    for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','List Bullet','List Number','Caption','Header','Footer']:
        s=doc.styles[name];s.font.name='Times New Roman';s.font.color.rgb=RGBColor(0,0,0)
        for rfonts in s.element.xpath('.//w:rFonts'):
            for attr in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
                rfonts.attrib.pop(qn('w:'+attr),None)
        s.paragraph_format.space_after=Pt(6);s.paragraph_format.line_spacing=1.1
    doc.styles['Normal'].font.size=Pt(12)
    doc.styles['Title'].font.size=Pt(18);doc.styles['Title'].font.bold=True
    doc.styles['Heading 1'].font.size=Pt(15);doc.styles['Heading 2'].font.size=Pt(12)
    for n in ['Heading 1','Heading 2']:
        doc.styles[n].font.bold=True;doc.styles[n].paragraph_format.keep_with_next=True
        doc.styles[n].paragraph_format.space_before=Pt(12)
    for b in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'): b.set(qn('w:val'),'nil')
    doc.styles['Subtitle'].font.size=Pt(11)
    footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=footer.add_run();r.font.size=Pt(10)
    fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');r._r.addnext(fld)
    doc.core_properties.author='';doc.core_properties.last_modified_by=''


def table(doc,rows):
    cols=len(rows[0]);tb=doc.add_table(rows=1,cols=cols);tb.alignment=WD_TABLE_ALIGNMENT.CENTER;tb.autofit=False
    widths={3:[1.37,3.35,1.78],4:[1.2,1.25,1.85,2.2],2:[1.65,4.85]}.get(cols,[6.5/cols]*cols)
    # Give explanatory cells enough space in the simplified documents.
    if cols==3 and rows[0][0]=='Arıza adayı': widths=[0.75,1.45,4.3]
    if cols==3 and rows[0][0]=='Dönem': widths=[0.65,2.8,3.05]
    if cols==4 and rows[0][0]=='Önerilen bölge': widths=[1.1,1.2,1.15,3.05]
    if cols==4 and rows[0][0]=='Kullanılabilen boş kapasite': widths=[1.45,1.35,1.35,2.35]
    for col,w in zip(tb.columns,widths):col.width=Inches(w)
    borders=OxmlElement('w:tblBorders')
    for side in ['top','left','bottom','right','insideH','insideV']:
        e=OxmlElement('w:'+side);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
    tb._tbl.tblPr.append(borders)
    for i,vals in enumerate(rows):
        cells=tb.rows[0].cells if i==0 else tb.add_row().cells
        for j,(cell,txt) in enumerate(zip(cells,vals)):
            cell.width=Inches(widths[j]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP
            tcPr=cell._tc.get_or_add_tcPr();marg=OxmlElement('w:tcMar')
            for side in ['top','bottom','left','right']:
                e=OxmlElement('w:'+side);e.set(qn('w:w'),'75');e.set(qn('w:type'),'dxa');marg.append(e)
            tcPr.append(marg)
            p=cell.paragraphs[0];p.paragraph_format.space_after=Pt(3);p.paragraph_format.line_spacing=1.05
            inline(p,txt)
            for run in p.runs:run.font.name='Times New Roman';run.font.size=Pt(10.5)
            if i==0:
                shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E7E6E6');tcPr.append(shade)
                for run in p.runs:run.bold=True
                p.paragraph_format.keep_with_next=True
            if len(rows)<=4 and i<len(rows)-1:
                p.paragraph_format.keep_with_next=True
        trPr=tb.rows[i]._tr.get_or_add_trPr()
        if i==0:trPr.append(OxmlElement('w:tblHeader'))
        trPr.append(OxmlElement('w:cantSplit'))
    doc.add_paragraph().paragraph_format.space_after=Pt(0)


def build(name):
    doc=Document();setup(doc)
    lines=(ROOT/(name+'.md')).read_text().splitlines();i=0
    while i<len(lines):
        s=lines[i].strip()
        if not s:i+=1;continue
        if s.startswith('# '):doc.add_paragraph(s[2:],'Title');i+=1;continue
        if s.startswith('## '):doc.add_paragraph(s[3:],'Heading 1');i+=1;continue
        if s.startswith('### '):doc.add_paragraph(s[4:],'Heading 2');i+=1;continue
        if s.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                vals=[x.strip() for x in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r'[:\- ]+',v) for v in vals):rows.append(vals)
                i+=1
            table(doc,rows);continue
        if s.startswith('$$'):
            key=EQ_NAMES[s.strip('$ ').strip()];add_equation(doc,key);i+=1;continue
        if s.startswith('- '):p=doc.add_paragraph(style='List Bullet');inline(p,s[2:]);i+=1;continue
        if re.match(r'^\d+\. ',s):p=doc.add_paragraph(style='List Number');inline(p,re.sub(r'^\d+\. ','',s));i+=1;continue
        p=doc.add_paragraph(style='Subtitle' if i==2 else 'Normal');inline(p,s);i+=1
    out=ROOT/(name+'.docx');doc.save(out)
    print(out)


if __name__=='__main__':
    build('P4_bilimsel_analiz');build('P4_deney_protokolu_taslagi')
