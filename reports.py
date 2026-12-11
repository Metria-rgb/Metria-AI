import io, re
from pathlib import Path
from xml.sax.saxutils import escape
from matplotlib import get_data_path
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4

def make_pdf(body):
    font=Path(get_data_path())/'fonts'/'ttf'/'DejaVuSans.ttf'
    pdfmetrics.registerFont(TTFont('Metria',str(font)))
    buf=io.BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=42,leftMargin=42,topMargin=66,bottomMargin=48)
    normal=ParagraphStyle('body',fontName='Metria',fontSize=10,leading=15,textColor=HexColor('#222629'),spaceAfter=6,splitLongWords=True)
    heading=ParagraphStyle('head',parent=normal,fontSize=14,leading=19,textColor=HexColor('#0965D8'),spaceBefore=10)
    story=[]
    for line in body.splitlines():
        if not line.strip(): story.append(Spacer(1,6)); continue
        if re.fullmatch(r'\s*[-|: ]{3,}',line): continue
        is_head=line.startswith('#')
        line=re.sub(r'^#+\s*','',line).replace('**','').replace('`','')
        story.append(Paragraph(escape(line),heading if is_head else normal))
    if not story: story=[Paragraph('METRIA.AI',normal)]
    def frame(c,d):
        w,h=A4;c.setFillColor(HexColor('#103B72'));c.rect(0,h-48,w,48,fill=1,stroke=0);c.setFont('Metria',15);c.setFillColor(HexColor('#FFFFFF'));c.drawString(42,h-30,'METRIA.AI  /  ARCH X');c.setFont('Metria',9);c.setFillColor(HexColor('#666666'));c.drawString(42,25,'ARCH X • АЖиОЗ 25-2');c.drawRightString(w-42,25,str(d.page))
    doc.build(story,onFirstPage=frame,onLaterPages=frame)
    return buf.getvalue()
