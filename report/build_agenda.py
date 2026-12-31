import os, matplotlib
from pathlib import Path
OUTDIR=Path(os.environ.get('PHAGECARE_OUT',Path(__file__).resolve().parent.parent))
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle
fd=os.path.join(os.path.dirname(matplotlib.__file__),'mpl-data/fonts/ttf/')
for n,f in [('DV','DejaVuSans'),('DV-B','DejaVuSans-Bold'),('DV-I','DejaVuSans-Oblique'),('DV-BI','DejaVuSans-BoldOblique')]: pdfmetrics.registerFont(TTFont(n,fd+f+'.ttf'))
pdfmetrics.registerFontFamily('DV',normal='DV',bold='DV-B',italic='DV-I',boldItalic='DV-BI')
TEAL=colors.HexColor('#007F82'); INK=colors.HexColor('#12293A'); GREY=colors.HexColor('#5B6B78'); BOX=colors.HexColor('#E8F1F2')
W,H=A4; LM=RM=18*mm
body=ParagraphStyle('b',fontName='DV',fontSize=8.6,leading=11.6,textColor=INK,spaceAfter=3)
h1=ParagraphStyle('h1',fontName='DV-B',fontSize=17,leading=21,textColor=INK,spaceAfter=2)
sub=ParagraphStyle('sub',parent=body,textColor=GREY,spaceAfter=4)
h2=ParagraphStyle('h2',fontName='DV-B',fontSize=10.2,leading=13,textColor=TEAL,spaceBefore=6,spaceAfter=2)
bul=ParagraphStyle('bul',parent=body,leftIndent=11,bulletIndent=1,spaceAfter=1.8)
num=ParagraphStyle('num',parent=body,leftIndent=14,bulletIndent=0,spaceAfter=1.8)
def P(t,s=body): return Paragraph(t,s)
def B(t): return Paragraph(t,bul,bulletText='•')
def N(i,t): return Paragraph(t,num,bulletText=f'{i}.')
BL='________'
def deco(c,doc):
    c.saveState(); c.setFillColor(TEAL); c.rect(0,H-4*mm,W,4*mm,stroke=0,fill=1)
    c.setFont('DV-B',7.5); c.drawString(LM,H-12*mm,'PHAGECARE  /  MENTOR MEETING')
    c.setStrokeColor(colors.HexColor('#DCE4E8')); c.line(LM,12*mm,W-RM,12*mm)
    c.setFont('DV',7.2); c.setFillColor(GREY); c.drawString(LM,8*mm,'Pilot documentation  •  Prepared 30 December 2026'); c.drawRightString(W-RM,8*mm,str(doc.page)); c.restoreState()
doc=BaseDocTemplate(str(OUTDIR/'mentor_meeting_agenda.pdf'),pagesize=A4,leftMargin=LM,rightMargin=RM,topMargin=17*mm,bottomMargin=15*mm,title='Mentor meeting agenda: PhageCare host-genus pilot',author='PhageCare')
doc.addPageTemplates([PageTemplate(id='p',frames=[Frame(LM,15*mm,W-LM-RM,H-32*mm,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)],onPage=deco)])
S=[P('Mentor meeting agenda',h1),P('PhageCare host-genus pilot',sub),
 P(f'<b>Date and time:</b> {BL}&nbsp;&nbsp;&nbsp; <b>Slot length:</b> {BL} min (the minutes below are a suggestion; scale them to fit)'),
 P('<b>Please read beforehand:</b> PhageCare_Pilot_Report_2.pdf (9 pages) and evo_decision_rule.md (about 2 pages).'),
 P('What I want out of this meeting',h2),
 N(1,'Agreement on what the project can claim, so I write it up correctly.'),
 N(2,'A yes or no on the Evo decision rule, so I can commit it as final before any Evo result exists.'),
 N(3,'A decision on whether and how to spend GPU time.'),
 P('1. Where the pilot stands (5 min)',h2),
 B('Question: does accuracy hold when closely related phages are kept out of training? The Evo 1 vs 6-mer comparison is still open because the Evo arm has not been run.'),
 B('6-mer accuracy fell from 100.0% (90/90) on a random split to 91.1% (82/90) on a grouped split, a drop of 8.9 points.'),
 B('All eight grouped errors come from 2 of the 24 similarity groups, so the 90 genomes are not 90 independent test cases.'),
 P('2. Findings I want to check with you (10 min)',h2),
 B('<b>The −8.9 is the mild end of a curve.</b> The 6-mer\'s median accuracy is 75.6% when groups are linked at 50% similarity and 61.1% at 10%. On <i>Arthrobacter</i> vs <i>Microbacterium</i> alone it falls to chance.'),
 B('<b>A lookup that copies the nearest relative scores 100% on the random split</b> and a median 97.2% on the 70% grouped split, so the random score alone does not show the 6-mer learned more than relatedness.'),
 B('<b>GC content separates only <i>Lactococcus</i></b> (about 62–64% overall), so the three-class score is flattered by one easy class.'),
 B('<b>Uncertainty is large.</b> With whole groups as the unit, the original drop has a 95% interval of 0 to 24 points.'),
 B('Is this reading fair, and what am I missing?'),
 P('3. Decisions I need from you (20 min)',h2),
 N(1,'<b>Scope.</b> Is evaluation sensitivity a defensible scope for a student research report?'),
 N(2,'<b>Claims.</b> What can I claim from the archived results, and what documentation is missing?'),
 N(3,'<b>Headline.</b> Which grouping threshold should lead (70% is my original choice), and should the headline be the three-class score or the harder two-class problem? Should I also hold out whole phage genera?'),
 N(4,'<b>Evo decision rule.</b> Is a single primary comparison (Evo minus 6-mer, 70% grouping, group-level interval) acceptable? The most likely outcome is "no resolvable difference", because the intervals are about 20 points wide.'),
 N(5,f'<b>GPU time.</b> After the timing cell on three genomes gives an estimate, how much may I spend? My plan is to rent a Colab session, not buy hardware. Budget: {BL}'),
 N(6,'<b>Supervision and review.</b> What requirements apply before any further biological work?'),
 N(7,'<b>Educational component.</b> Would the non-biological photo-album demonstration of data dependence work as a separate piece?'),
 P('4. What I will do next if you agree (5 min)',h2),
 B('Finalise and commit the decision rule. Run the Evo timing cell, then the full run if the estimate fits the budget.'),
 B('Report the pilot as an evaluation-sensitivity example until Evo has been compared.'),
 B('Later: check whether these genomes overlap Evo\'s pretraining data, and widen the panel (more host genera, hosts with similar GC).'),
 P('What I am not claiming',h2),
 B('No host range, infectivity or therapeutic claim. A recorded isolation host is not a host range.'),
 B('No result about Evo yet, and no statistically established effect size (the intervals are rough, with 24 groups).'),
 P('Notes and decisions from the meeting',h2)]
rows=[[''] for _ in range(3)]+[[P(f'<b>Agreed actions and dates:</b>')]]
t=Table(rows+[['']],colWidths=[W-LM-RM],rowHeights=[7*mm]*3+[6*mm,7*mm])
t.setStyle(TableStyle([('LINEBELOW',(0,0),(-1,2),0.4,colors.HexColor('#C9D4DA')),('LINEBELOW',(0,4),(-1,4),0.4,colors.HexColor('#C9D4DA')),('VALIGN',(0,0),(-1,-1),'BOTTOM')]))
S.append(t)
doc.build(S); print('built')
