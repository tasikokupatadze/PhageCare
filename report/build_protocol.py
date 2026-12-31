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
W,H=A4; LM=RM=16*mm
body=ParagraphStyle('b',fontName='DV',fontSize=8.5,leading=11.4,textColor=INK,spaceAfter=2.4)
h1=ParagraphStyle('h1',fontName='DV-B',fontSize=15,leading=18,textColor=INK,spaceAfter=1)
sub=ParagraphStyle('sub',parent=body,textColor=GREY,spaceAfter=2)
h2=ParagraphStyle('h2',fontName='DV-B',fontSize=9.6,leading=12,textColor=TEAL,spaceBefore=5.5,spaceAfter=2)
bul=ParagraphStyle('bul',parent=body,leftIndent=11,bulletIndent=1,spaceAfter=1.4,bulletFontName='DV')
sb=ParagraphStyle('sb',parent=bul,leftIndent=21,bulletIndent=12)
def P(t,s=body): return Paragraph(t,s)
def B(t): return Paragraph(t,bul,bulletText='•')
def SB(t): return Paragraph(t,sb,bulletText='–')
def C(t): return Paragraph(t,bul,bulletText='☐')
BL='________'
def deco(c,doc):
    c.saveState(); c.setFillColor(TEAL); c.rect(0,H-4*mm,W,4*mm,stroke=0,fill=1)
    c.setFont('DV-B',7.2); c.drawString(LM,H-10*mm,'PHAGECARE  /  LAB VALIDATION PROTOCOL  (DRAFT)')
    c.setStrokeColor(colors.HexColor('#DCE4E8')); c.line(LM,10*mm,W-RM,10*mm)
    c.setFont('DV',6.8); c.setFillColor(GREY); c.drawString(LM,6.5*mm,'Pilot documentation  •  Prepared 31 December 2026  •  Outline for mentor and lab review, not a bench SOP'); c.drawRightString(W-RM,6.5*mm,str(doc.page)); c.restoreState()
doc=BaseDocTemplate(str(OUTDIR/'lab_protocol.pdf'),pagesize=A4,leftMargin=LM,rightMargin=RM,topMargin=14*mm,bottomMargin=12*mm,title='Lab validation protocol (draft): PhageCare',author='PhageCare')
doc.addPageTemplates([PageTemplate(id='p',frames=[Frame(LM,12*mm,W-LM-RM,H-26*mm,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)],onPage=deco)])
S=[P('Lab validation protocol',h1),
 P(f'<b>Status:</b> outline of design and analysis for review. Media, incubation, plating and safety details are for the supervising lab to specify. Nothing starts without written approval. &nbsp;<b>Mentor:</b> {BL} &nbsp;<b>Lab and site:</b> {BL}',sub),
 P('1. Question',h2),
 P('Does the recorded isolation host match measured host range for these phages? Among phages where a model\'s predicted genus differs from the recorded isolation genus, what share really infect at least one strain of the predicted genus, compared with the nearest-relative lookup and with chance? <i>Why not "what share of predictions are confirmed"?</i> A phage that grew on its isolation host confirms a correct prediction automatically, so that share would only repeat the pilot\'s accuracy. Only predictions that differ from the label are new associations.'),
 P('2. Design',h2),
 B('<b>Phages:</b> about 24 from 8 similarity lineages, 3 per lineage, subject to availability (substitutes keep at least 3 lineages per host). Lineages are the independent units, so more lineages beat more phages.'),
 SB('<i>Arthrobacter</i> records: group 8 <i>Bridgettevirus</i>, group 9 <i>Coralvirus</i>, group 23 <i>Nanditavirus</i> (the lineages the 6-mer gets wrong) and group 15 <i>Yangvirus</i>.'),
 SB('<i>Microbacterium</i> records: group 10 <i>Krampusvirus</i>, group 14 <i>Quhwahvirus</i>, group 16 <i>Squashvirus</i>, group 18 <i>Paopuvirus</i>.'),
 B('<b>Hosts:</b> <i>Arthrobacter globiformis</i> and <i>Microbacterium foliorum</i>, plus at least one extra strain of each genus if available (the criterion is "at least one strain of the genus"). <i>Lactococcus lactis</i> only if the lab can culture it; without it the study covers the harder two-class problem.'),
 B('<b>Replicates:</b> 3 independent runs. About 24 phages × 4 strains × 3 = roughly 290 spot series.'),
 P('3. Assay and scoring (proposal for the lab to confirm)',h2),
 B('Spot titration: serial dilutions of each phage on a lawn of each strain, with a known-positive phage and a buffer-only spot on every plate.'),
 B('<b>Infection</b> = individual plaques at some dilution. <b>Inconclusive</b> = clearing at high titre without plaques (for example lysis from without). <b>No infection</b> = no effect. Inconclusive results are repeated and counted separately, never as infection.'),
 P('4. Blinding and records',h2),
 B('Predictions (6-mer, nearest relative and, once run, Evo) are committed to the repository before testing. The person scoring plates does not see them. Phages are chosen by lineage, never by their predictions.'),
 B('Scoring rules and the analysis below are fixed before the first plate is read. Deviations are logged with a date and reason.'),
 P('5. Outcomes and analysis',h2),
 B('<b>P1:</b> share of phages that infect a strain outside their recorded isolation genus (label noise), by phage and by lineage.'),
 B('<b>P2:</b> among phages whose predicted genus differs from the recorded genus, the share confirmed by infection, for each method, the lookup and chance.'),
 B('Report counts first, then exact 95% intervals, with whole lineages as the unit as in the pilot. The number of disagreeing predictions may be too small for any interval; then I report counts only.'),
 P('6. What it can and cannot show',h2),
 B('It can show whether labels understate host range, and whether the model\'s "errors" are real cross-genus infections.'),
 B('It cannot rank Evo against k-mers: with about 24 phages the intervals are far too wide. It supports no therapeutic or clinical claim.'),
 P('7. Before starting',h2),
 C('Supervising mentor and bench supervisor named'), C('Institutional and biosafety approval in writing'),
 C('Phages and host strains confirmed in hand, with source and permission to use'), C('Hours per week and costs agreed'), C('Authorship and data ownership agreed'),
 P('8. Timeline (suggested)',h2),
 P('Weeks 0–2 approvals and protocol. Weeks 2–4 feasibility run on about 5 phages. Weeks 4–10 main panel. Weeks 10–12 analysis and write-up. Optional extension if the lab has sequencing: newly isolated phages, with the isolation host kept sealed until predictions are committed.')]
doc.build(S); print('built')
