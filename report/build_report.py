import json, os, matplotlib
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, PageBreak

from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
FIGS=str(ROOT/'report'/'figs')+'/'
OUTDIR=Path(os.environ.get('PHAGECARE_OUT',ROOT))
fd=os.path.join(os.path.dirname(matplotlib.__file__),'mpl-data/fonts/ttf/')
pdfmetrics.registerFont(TTFont('DV',fd+'DejaVuSans.ttf')); pdfmetrics.registerFont(TTFont('DV-B',fd+'DejaVuSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('DV-I',fd+'DejaVuSans-Oblique.ttf')); pdfmetrics.registerFont(TTFont('DV-BI',fd+'DejaVuSans-BoldOblique.ttf'))
pdfmetrics.registerFontFamily('DV',normal='DV',bold='DV-B',italic='DV-I',boldItalic='DV-BI')
TEAL=colors.HexColor('#007F82'); INK=colors.HexColor('#12293A'); GREY=colors.HexColor('#5B6B78'); BOX=colors.HexColor('#E8F1F2'); BAND=colors.HexColor('#F0F5F6')
W,H=A4; LM=RM=19*mm
body=ParagraphStyle('b',fontName='DV',fontSize=9.4,leading=14,textColor=INK,spaceAfter=6)
small=ParagraphStyle('s',parent=body,fontSize=7.8,leading=10.6,textColor=GREY,spaceAfter=4)
cap=ParagraphStyle('c',parent=small,spaceBefore=2,spaceAfter=8)
h1=ParagraphStyle('h1',fontName='DV-B',fontSize=21,leading=26,textColor=INK,spaceAfter=4,spaceBefore=12)
sub=ParagraphStyle('sub',parent=body,textColor=GREY,fontSize=9.4,spaceAfter=8)
h2=ParagraphStyle('h2',fontName='DV-B',fontSize=12.2,leading=16,textColor=TEAL,spaceBefore=8,spaceAfter=4)
bul=ParagraphStyle('bul',parent=body,leftIndent=11,bulletIndent=1,spaceAfter=4)
cell=ParagraphStyle('cell',parent=body,fontSize=8.4,leading=11.2,spaceAfter=0)
cellb=ParagraphStyle('cellb',parent=cell,fontName='DV-B')
cellh=ParagraphStyle('cellh',parent=cell,fontName='DV-B',textColor=colors.white)
refs=ParagraphStyle('ref',parent=body,fontName='DV-B',fontSize=9,leading=12.5,spaceAfter=1)
link=ParagraphStyle('lnk',parent=small,textColor=TEAL,spaceAfter=2)

def P(t,s=body): return Paragraph(t,s)
def B(t): return Paragraph(t,bul,bulletText='•')
def box(title,text):
    t=Table([[P(f'<b><font color="#007F82">{title}</font></b>',ParagraphStyle('bt',parent=body,spaceAfter=3))],[P(text,ParagraphStyle('bx',parent=body,spaceAfter=0))]],colWidths=[W-LM-RM-8*mm])
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),BOX),('LEFTPADDING',(0,0),(-1,-1),10),('RIGHTPADDING',(0,0),(-1,-1),10),('TOPPADDING',(0,0),(0,0),9),('BOTTOMPADDING',(0,-1),(-1,-1),10),('ROUNDEDCORNERS',[7,7,7,7])]))
    return t
def img(name,w_mm=162):
    from PIL import Image as PI
    iw,ih=PI.open(FIGS+name).size
    w=w_mm*mm; return Image(FIGS+name,width=w,height=w*ih/iw)
def table(rows,widths,head=True,boldrows=(),shade=(),pad=5):
    data=[[P(c,cellh if (head and i==0) else (cellb if i in boldrows else cell)) for c in r] for i,r in enumerate(rows)]
    t=Table(data,colWidths=[x*mm for x in widths],repeatRows=1 if head else 0)
    st=[('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),pad),('BOTTOMPADDING',(0,0),(-1,-1),pad),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,1),(-1,-1),0.4,colors.HexColor('#DCE4E8'))]
    if head: st+= [('BACKGROUND',(0,0),(-1,0),INK),('ROUNDEDCORNERS',[5,5,0,0])]
    for r in shade: st.append(('BACKGROUND',(0,r),(-1,r),BAND))
    t.setStyle(TableStyle(st)); return t

def deco(c,doc):
    c.saveState(); c.setFillColor(TEAL); c.rect(0,H-4*mm,W,4*mm,stroke=0,fill=1)
    c.setFont('DV-B',8); c.setFillColor(TEAL); c.drawString(LM,H-17*mm,'PHAGECARE  /  RESEARCH RECORD')
    c.setStrokeColor(colors.HexColor('#DCE4E8')); c.line(LM,14*mm,W-RM,14*mm)
    c.setFont('DV',7.6); c.setFillColor(GREY)
    c.drawString(LM,9.5*mm,'Pilot documentation  •  Revised 30 December 2026  •  CPU results re-run in a fresh environment')
    c.drawRightString(W-RM,9.5*mm,str(doc.page)); c.restoreState()

doc=BaseDocTemplate(str(OUTDIR/'PhageCare_Pilot_Report_2.pdf'),pagesize=A4,leftMargin=LM,rightMargin=RM,topMargin=24*mm,bottomMargin=19*mm,title='How evaluation changes reported accuracy (revised)',author='PhageCare')
doc.addPageTemplates([PageTemplate(id='p',frames=[Frame(LM,19*mm,W-LM-RM,H-43*mm,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)],onPage=deco)])
S=[]
# ---------- page 1
S+= [P('How evaluation changes reported accuracy',h1),
 P('A review of my host-genus pilot, prepared for mentor discussion. Revised 30 December 2026 to add the repeated-split results, the group structure, two extra baselines, a grouping-threshold sweep, group-level intervals and next steps.',sub),
 P('Research question',h2),
 P('How does the accuracy of my host-genus pilot change between a random evaluation and a grouped evaluation, where closely related phages are kept on the same side of the split? The wider question I started with, whether a DNA language model (Evo 1) predicts host genus better than plain k-mer counting, is still open because the Evo arm has not been run.'),
 box('Main observation','With a 6-mer classifier, accuracy fell from <b>100.0% (90/90)</b> on the random split to <b>91.1% (82/90)</b> on the grouped split, a drop of <b>8.9 percentage points</b>. On ten further fold assignments the drop was positive every time but varied a lot: <b>3.3 to 20.0 points, median 5.6</b>. With whole similarity groups as the unit, the 95% interval for the original drop is 0 to 24 points. That is the mild end of a steeper curve. When relatives are removed more strictly, the 6-mer\'s median accuracy falls to 75.6% (50% threshold) and 61.1% (10% threshold). A lookup that copies the host of the most similar training genome also scores 100% on the random split, so that score alone does not show the 6-mer learned more than relatedness. The 6-mer numbers at the original 70% threshold come from the existing notebook and were reproduced when its CPU cells were re-run.'),
 Spacer(1,8), img('fig1.png',150),
 P('Figure 1. Aggregate accuracy from the notebook, pooled over three folds (90 evaluated genomes per bar). The axis starts at zero. The Evo 1 result is not drawn because it was not run; it is not zero.',cap),
 P('What was measured',h2),
 P('The notebook classifies the <b>recorded isolation-host genus</b> of 90 complete phage genomes: 30 each for <i>Arthrobacter</i>, <i>Lactococcus</i> and <i>Microbacterium</i>. That is not evidence of biological host range, infectivity, therapeutic benefit or clinical performance.'),
 PageBreak()]
# ---------- page 2
S+= [P('Evidence and interpretation',h1),
 P('How the two evaluations differ',h2),
 P('I compared the 90 genomes pairwise (BLAST+ with VIRIDIC\'s similarity calculation) and linked every pair at 70% similarity or above, which gives <b>24 groups</b>. Linking is transitive and ignores host labels. I then made two three-fold splits and reused them for every method. The <b>random</b> split is stratified by host genus. The <b>grouped</b> split holds out whole groups together.'),
 table([['Split','Median similarity to closest training genome','Highest','Test genomes with a training relative at 70% or above'],
        ['Random','91.95%','99.988%','77 of 90'],['Grouped','1.35%','64.23%','0 of 90']],[26,56,26,58],shade=(2,)),
 P('Source: notebook section 2 output (folds.csv).',small),
 P('Recorded aggregate results',h2),
 table([['Method','Random','Grouped','Change (points)'],
        ['<b>6-mer, all genomes</b>','100.0% (90/90)','91.1% (82/90)','−8.9'],
        ['&nbsp;&nbsp;<i>Arthrobacter</i>','100.0% (30/30)','73.3% (22/30)','−26.7'],
        ['&nbsp;&nbsp;<i>Lactococcus</i>','100.0% (30/30)','100.0% (30/30)','0.0'],
        ['&nbsp;&nbsp;<i>Microbacterium</i>','100.0% (30/30)','100.0% (30/30)','0.0'],
        ['<b>Training majority</b>','33.3% (30/90)','30.0% (27/90)','−3.3'],
        ['<b>Frozen Evo 1</b>','Not run','Not run','Not run']],[58,38,38,32],shade=(2,3,4)),
 P('Source: PhageCare_host_genus_pilot.ipynb, outputs of the baseline and repeated-split cells (sections 3 and 6).',small),
 P('How to read the difference',h2),
 P('Accuracy is correct labels divided by evaluated records. For 6-mers, 82/90 − 90/90 = −8/90, or −8.9 points. The two splits do differ in the intended way: 77 of 90 random test genomes had a close relative in training, and none did on the grouped split. So the random score was measured on genomes that mostly had near relatives available. Whether closeness is what causes the drop is answered by the extra controls and the threshold sweep later in this report: a lookup of the nearest relative also scores 100% on the random split, but it still does well on the grouped split.'),
 P('The training-majority baseline is not a random-guess model, and its −3.3 comes from fold composition rather than a harder task. Random folds hold 10 genomes per host, so the training data is balanced and the alphabetical tie-break predicts <i>Arthrobacter</i> every time, which gives 30/90 by construction. Grouped folds hold between 7 and 12 <i>Lactococcus</i> genomes, so in one fold the training majority becomes <i>Lactococcus</i> and the score changes.'),
 KeepTogether([img('fig4.png',118),P('Figure 2. Fictional photo albums showing why familiar groups can affect an evaluation. A conceptual illustration, not experimental data and not the composition of the real pilot.',cap)]),
 PageBreak()]
# ---------- page 3
S+= [P('Where the errors are',h1),
 P('The eight grouped errors are two lineages',h2),
 P('On the grouped split all eight 6-mer errors are <i>Arthrobacter</i>, and they come from only two of the 24 groups: <b>group 8 (<i>Bridgettevirus</i>, 5 of 5 wrong)</b> and <b>group 23 (<i>Nanditavirus</i>, 3 of 3 wrong)</b>. The other 22 groups were classified correctly. So the −8.9 points is closer to "two lineages were missed out of 24" than to "eight independent mistakes", and I should not treat the 90 genomes as 90 independent test cases.'),
 P('Ten repeated splits',h2),
 P('To see whether the drop was a lucky or unlucky split, I made ten further random and grouped assignments of the same 90 genomes. They were fixed before I looked at any predictions. Random accuracy had a median of 100% (range 94.4% to 100%). Grouped accuracy had a median of 93.3% (range 80.0% to 96.7%). The paired drop had a median of 5.6 points and ranged from 3.3 to 20.0. The 81 grouped errors across the ten repeats were 61 <i>Arthrobacter</i>, 20 <i>Microbacterium</i> and 0 <i>Lactococcus</i>.'),
 img('fig2.png',140),
 P('Figure 3. Drop in accuracy from the random to the grouped split for the original assignment and for ten repeats. In repeats 1 and 3, all eight genomes of groups 8 and 23 were misclassified again.',cap),
 P('Errors are concentrated in a few groups',h2),
 P('Only seven of the 24 groups were ever misclassified. Group 9 (<i>Coralvirus</i>, five <i>Arthrobacter</i> genomes) was wrong in 45 of its 50 held-out appearances across the repeats, yet it was classified correctly in the original split. Groups 8 and 23 were wrong in 10 of 50 and 6 of 30 repeat appearances. Which lineages get missed therefore changes with the split, which is one reason the size of the drop moves so much.'),
 img('fig3.png',145),
 P('Figure 4. Groups with at least one error. Each genome is held out once per split, so a group of five appears 5 times in the original split and 50 times across ten repeats. These group tallies are descriptive counts from the re-run predictions and are not printed in the notebook output.',cap),
 P('What the repeats do and do not show',h2),
 P('The direction of the effect is the same in all ten repeats. But the repeats only re-slice the same 90 genomes, so they show how sensitive the result is to the split. They are <b>not</b> a confidence interval for how a 6-mer classifier would do on new phages.'),
 P('Two extra controls',h2),
 P('I added two controls with the same folds as the 6-mer: a <b>nearest-relative lookup</b> (predict the host of the most similar training genome from the similarity matrix; if a test genome has no hit at all, use the training majority) and a <b>base-composition</b> classifier (GC content, with and without genome length, through the same standardization and logistic regression). The code and a results table are in the repository folder <i>baselines</i>.'),
 table([['Method','Random, 10 repeats: median (range)','Grouped, 10 repeats: median (range)','Original grouped split','Grouped, the 60 <i>Arthrobacter</i> and <i>Microbacterium</i> genomes only (median)'],
   ['<b>6-mer</b>','100.0% (94.4–100)','93.3% (80.0–96.7)','82/90','90.0%'],
   ['Nearest relative','100.0% (94.4–100)','97.2% (92.2–100)','78/90','95.8%'],
   ['GC only','62.2% (62.2–64.4)','64.4% (57.8–70.0)','56/90','46.7%'],
   ['GC + length','58.3% (55.6–63.3)','57.2% (47.8–61.1)','46/90','37.5%']],[30,34,34,26,48],shade=(2,4)),
 P('Source: baselines/extra_baselines_results.csv. Chance on the 60-genome subset is 50%. On the original grouped split, correct per host genus (of 30): 6-mer 22 / 30 / 30 and nearest relative 29 / 30 / 19 for <i>Arthrobacter</i> / <i>Lactococcus</i> / <i>Microbacterium</i>; GC only 6 / 30 / 20.',small),
 P('What I take from it',h2),
 B('<b>The random score does not separate the 6-mer from a lookup.</b> Copying the nearest relative also gets 100% on the random split, so 100% there is what close relatives make easy.'),
 B('<b>The grouped split is not "unrelated".</b> The lookup still scores a median 97.2% on the repeated grouped splits although no training genome is 70% similar or more. The threshold sweep below supports a simple reading: similarity below 70% still carries host signal, and a median of 18 of 90 test genomes still have a training neighbour at 50% or more. The lookup scored lower (78/90) on the original grouped split, partly because 4 test genomes have no hit to any training genome and were all wrong. So the 6-mer drop is not a clean "relatives removed" effect.'),
 B('<b>GC content separates <i>Lactococcus</i> and little else.</b> GC alone gets all 30 <i>Lactococcus</i> phages right but is near chance on the other two genera. The three-class accuracy is therefore flattered by one easy class. On the 60 high-GC genomes, the 6-mer scored 60/60 on the random split and 52/60 (86.7%) on the original grouped split.'),
 B('<b>6-mers add real information beyond GC.</b> The 6-mer is far above GC alone on the two hard genera, so the errors are not simply a GC effect.'),
 P('These controls are exploratory. Each is one run on the same 90 genomes, and the nearest-relative lookup uses whole-genome similarity, which is more information than 6-mer counts carry.'),
 PageBreak(),P('Making the grouping stricter',h1),
 P('The notebook holds out genomes that are linked at 70% similarity or more. I repeated the ten-assignment procedure at other thresholds, so that genomes linked at or above 90, 50, 30, 20 or 10% are held out together, and scored the 6-mer and the lookup each time. A lower threshold forces test genomes further from anything in training. At 70% this reproduces the notebook\'s repeats exactly.'),
 img('sweep.png',138),
 P('Figure 5. Accuracy against grouping threshold. Lines are medians and shaded bands are the range over ten assignments. "Random" is an ordinary stratified split. The 5% threshold gives the same groups as 10%, and linking any non-zero similarity puts all 90 genomes into one group, so neither is drawn.',cap),
 table([['Genomes linked at or above','Groups','Test genomes with a training neighbour at 50% or more (median)','6-mer, all 90 (median)','Lookup, all 90 (median)','6-mer, 60-genome subset (median)'],
   ['Random split','–','85','100.0%','100.0%','100.0%'],
   ['90%','50','60','94.4%','100.0%','91.7%'],
   ['<b>70% (notebook)</b>','24','18','93.3%','97.2%','90.0%'],
   ['50%','19','0','75.6%','86.1%','63.3%'],
   ['30%','18','0','70.6%','76.1%','55.8%'],
   ['20%','17','0','69.4%','78.9%','54.2%'],
   ['10%','15','0','61.1%','74.4%','41.7%']],[28,19,38,25,26,30],shade=(3,)),
 P('Source: baselines/threshold_sweep_results.csv. Chance is 33% for all 90 genomes if you always guess the commonest host, and 50% on the 60-genome subset.',small),
 B('<b>The size of the drop depends on how strictly relatives are removed.</b> It is 7 points at 70%, 24 at 50% and 39 at 10% for the 6-mer on all 90 genomes. The notebook\'s −8.9 sits at the mild end.'),
 B('<b>The 70% rule is leaky.</b> The cliff between 70% and 50% matches test genomes that still have a 50–64% similar relative in training.'),
 B('<b>On the harder two-class problem the 6-mer falls to chance.</b> It reaches about 56% at 30% and 42% at 10%, against 50% chance.'),
 B('<b>The lookup\'s median is higher than the 6-mer\'s at every threshold, but the ranges overlap.</b> The group-level intervals on the next page show the gap is clearly below zero only at 50%. The 6-mer is not clearly beating the lookup anywhere on this curve.'),
 P('Caveats. At low thresholds there are only 15 groups and three of them hold 34 of the 90 genomes, so the ten assignments are less independent than at 70%. Changing the threshold also changes which lineages are held out, so it is not a pure difficulty dial.'),
 PageBreak(),P('Whole groups as the unit',h1),
 P('The 90 genomes fall into 24 groups at 70%, so I resampled whole groups with replacement (10,000 draws, fixed seed) to get 95% intervals. For the ten-assignment rows, each genome\'s correctness is first averaged over the ten assignments. Drops are random minus grouped accuracy, in points.'),
 table([['Setting','6-mer grouped accuracy','6-mer drop','Lookup drop','6-mer minus lookup, grouped accuracy'],
   ['Original 70% split','91.1% (76.5–100.0)','8.9 (0.0–24.2)','13.3 (2.6–28.2)','+4.4 (−14.0 to 23.4)'],
   ['70%, ten assignments','91.0% (78.9–98.1)','8.4 (1.7–20.3)','2.9 (1.1–5.3)','−5.6 (−17.1 to 1.1)'],
   ['50%, ten assignments','74.8% (55.1–90.0)','24.7 (9.6–43.8)','13.4 (4.4–26.8)','−11.2 (−24.2 to −1.9)'],
   ['10%, ten assignments','63.7% (39.6–85.9)','35.8 (13.2–59.3)','23.4 (6.7–43.1)','−12.3 (−30.5 to 1.1)']],[36,35,31,31,41],shade=(2,4),pad=2.5),
 P('Source: baselines/group_report_intervals.csv. 95% intervals in brackets. They are rough: only 24 groups, two of them producing all the original errors, and a percentile bootstrap is unreliable with so few.',small),
 P('Where each method goes wrong',h2),
 P('Groups with an error from either method at 70%. "Original" counts genomes wrong in the notebook\'s grouped split; "repeats" is the share of held-out appearances wrong over ten assignments.',body),
 table([['Group','Phage genus','Host','Size','6-mer wrong, original','6-mer wrong, repeats','Lookup wrong, original','Lookup wrong, repeats'],
   ['7','Ilzatvirus','<i>Microbacterium</i>','5','0','10%','4','16%'],
   ['8','Bridgettevirus','<i>Arthrobacter</i>','5','5','20%','0','0%'],
   ['9','Coralvirus','<i>Arthrobacter</i>','5','0','<b>90%</b>','0','4%'],
   ['10','Krampusvirus','<i>Microbacterium</i>','5','0','0%','2','8%'],
   ['11','Dismasvirus','<i>Microbacterium</i>','1','0','20%','1','20%'],
   ['16','Squashvirus','<i>Microbacterium</i>','5','0','0%','0','6%'],
   ['17','Dismasvirus','<i>Microbacterium</i>','4','0','20%','4','20%'],
   ['18','Paopuvirus','<i>Microbacterium</i>','5','0','10%','0','4%'],
   ['23','Nanditavirus','<i>Arthrobacter</i>','3','3','20%','1','7%']],[17,27,30,15,22,21,22,20],shade=(3,5,7),pad=2),
 P('Source: baselines/group_report_per_group.csv. The other 15 groups had no errors from either method.',small),
 P('What I take from it',h2),
 B('<b>The direction is supported; the size is not.</b> The original drop has an interval of 0.0 to 24.2 points; averaged over ten assignments it is 8.4 (1.7 to 20.3).'),
 B('<b>The drop grows as the grouping gets stricter, but the 50% and 70% intervals overlap.</b> At 10% the lower bound (13.2) is above the 70% estimate (8.4). Suggestive, not established.'),
 B('<b>The lookup beats the 6-mer clearly only at 50%;</b> at 70% and 10% the gap\'s interval includes zero.'),
 B('<b>The two methods fail on different lineages.</b> The 6-mer errs in 2 of 24 groups on the original split and the lookup in 5, mostly <i>Microbacterium</i>. Across the repeats, 45 of the 6-mer\'s 81 errors come from group 9 (<i>Coralvirus</i>), which the lookup gets right in 48 of 50 appearances. Much of the gap at 70% is one lineage.'),
 B('<b>Macro-F1 stays close to accuracy.</b> 6-mer 0.910 (original grouped), median 0.933 over the repeats; lookup 0.863 and 0.972; GC only 0.600; training majority 0.225. On the 60-genome problem the 6-mer scores 0.864 and a median 0.900.'),
]
# ---------- page 4
S+= [PageBreak(),P('Literature context',h1),
 P('Three peer-reviewed publications relevant to interpreting evaluation claims in machine learning.',sub),
 P('[1] Kapoor, S., &amp; Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. Patterns, 4(9), 100804.',refs),
 P('https://doi.org/10.1016/j.patter.2023.100804',link),
 P('A survey of 294 papers across 17 fields; leakage can inflate reported results. Its case study is not evidence about PhageCare.'),
 P('[2] Whalen, S., Schreiber, J., Noble, W. S., &amp; Pollard, K. S. (2022). Navigating the pitfalls of applying machine learning in genomics. Nature Reviews Genetics, 23, 169–181.',refs),
 P('https://doi.org/10.1038/s41576-021-00434-9',link),
 P('A review of how the structure of genomic data can bias evaluations. It gives background for cautious interpretation, not validation of this pilot.'),
 P('[3] Walsh, I., Fishman, D., Garcia-Gasulla, D., et al. (2021). DOME: recommendations for supervised machine learning validation in biology. Nature Methods, 18, 1122–1127.',refs),
 P('https://doi.org/10.1038/s41592-021-01205-4',link),
 P('Community recommendations on transparent reporting of data, optimization, model and evaluation. They motivate disclosing what is missing, not a claim that this pilot complies.'),
 P('Synthesis',h2),
 P('The literature separates a score observed under one evaluation condition from evidence of broad generalization. Dependencies among data can make the former look too favorable [1,2], so reporting the evaluation condition with every accuracy is especially important in biological ML [3]. These sources are context, not direct evidence for the numbers in this pilot. Tools used in the pilot are credited in the notebook (BLAST+, VIRIDIC, scikit-learn).'),
 box('A narrow, defensible contribution','On one small panel, the pilot shows that a headline accuracy depends on how relatedness between training and test genomes is handled, and that the size of that dependence varies between splits and with how strictly relatives are removed. It does <b>not</b> compare 6-mers with Evo and makes no claim about host range or medical use.'),
 P('Provenance',h2),
 P('Values come from the saved output of PhageCare_host_genus_pilot.ipynb. On 30 December 2026 its CPU cells (sections 1–3 and 6) were re-run in a fresh Python environment with the notebook\'s pinned versions (NumPy 2.4.6, pandas 2.2.3, scikit-learn 1.6.1, SciPy 1.16.3), and every number in this report matched. The Evo cells (4–5) were not run. No data were changed. The per-group tallies in Figure 4, the GC means and the two extra baselines were computed afterwards from that re-run (baselines/extra_baselines.py, threshold_sweep.py and group_report.py) and are not part of the notebook.'),
]
# ---------- page 5
S+= [PageBreak(),P('Limitations and next steps',h1),
 P('What the evidence cannot establish',h2),
 B('<b>No Evo result.</b> There is no evidence that either representation is better. For reference, an Evo score of 82/90 on the grouped split would tie the 6-mer baseline.'),
 B('<b>Small, narrow panel.</b> 90 genomes, 24 similarity groups, three host genera and one selected host species per genus. Requiring a named phage genus and a digit in the strain identifier favors well-annotated lineages. The effective number of independent units is closer to 24 than to 90.'),
 B('<b>Uncertainty is only rough.</b> The repeats re-slice the same genomes. The group-level intervals are wide and rest on only 24 groups. There is no independent replication.'),
 B('<b>Relatedness is not fully removed.</b> The 70% rule still allows weaker relationships across folds, and a median of 18 of 90 test genomes still have a training neighbour at 50% or more. The threshold sweep shows that these matter. The grouped folds are also less balanced than the random ones.'),
 B('<b>The three-class score is flattered by <i>Lactococcus</i>,</b> which GC content alone separates. The harder test is <i>Arthrobacter</i> against <i>Microbacterium</i>.'),
 B('<b>Composition is not mechanism.</b> Genomic composition can separate the sampled lineages without saying what determines infection.'),
 B('<b>Evo pretraining overlap is unchecked.</b> "Held out" describes the logistic regression only, not the language model.'),
 B('<b>Labels.</b> A recorded isolation host is not a host range. The quality and meaning of the labels need scientific review.'),
 P('Mentor decision points',h2),
 B('Is evaluation sensitivity a defensible scope for a student research report?'),
 B('What claims can I make from the archived results, and what documentation is missing?'),
 B('Which grouping threshold should be the headline? 70% is the notebook\'s choice, but accuracy keeps falling at 50% and below. Should I also hold out whole phage genera?'),
 B('Should the headline result be the three-class score or the harder two-class problem (<i>Arthrobacter</i> against <i>Microbacterium</i>)?'),
 B('Is the Evo decision rule acceptable, in particular the single primary comparison at 70% grouping?'),
 B('Would a general, non-biological demonstration of data dependence (Figure 2) work as a separate educational component?'),
 B('What supervision or review requirements apply before any further biological work?'),
 PageBreak(),P('Next steps, in the order I suggest',h1),
 table([['#','Step','What it showed or would show','Status'],
  ['1','<b>Nearest-relative baseline.</b>','A lookup matches the 6-mer on the random split (100%) and still scores a median 97.2% on grouped repeats, so sub-70% similarity matters.','Done, exploratory'],
  ['2','<b>Base-composition baseline.</b>','GC alone separates <i>Lactococcus</i> only (about 62–64% overall). It does not explain the <i>Arthrobacter</i> errors, so my earlier GC guess was wrong.','Done, exploratory'],
  ['3','<b>Threshold sweep.</b>','Accuracy falls steadily as relatives are removed more strictly, and the 6-mer reaches chance on the two-class problem. The 70% result is the mild end of the curve.','Done, exploratory'],
  ['4','<b>Report per group and on the harder problem.</b>','The original drop has a group-level interval of 0 to 24 points. The two methods fail on different lineages, and one lineage (group 9) drives most of the 6-mer\'s repeat errors. Macro-F1 tracks accuracy.','Done, exploratory'],
  ['5','<b>Set the Evo decision rule in advance.</b> Drafted in evo_decision_rule.md, with an analysis script (baselines/evo_comparison.py) written before any Evo result exists.','One primary comparison (Evo minus 6-mer, 70% grouping, group-level interval) and three pre-stated outcomes. The most likely honest outcome is "no resolvable difference", because the intervals are about 20 points wide.','Drafted, needs mentor review'],
  ['6','<b>Run the Evo arm.</b> Start with the timing cell (three genomes), then decide on the full run. Rent a GPU session; do not buy hardware.','Fills the two missing rows. A tie is also a result.','GPU, after mentor OK'],
  ['7','<b>Check pretraining overlap</b> of the 90 sequences and close relatives against the Evo training corpus, or state it clearly as open.','Lets "held out" mean something stronger.','Scope with mentor'],
  ['8','<b>Widen the panel</b>: more host genera, more than one species per genus, more groups, a genus-level hold-out, and hosts with similar GC so base composition is not an easy shortcut.','Reduces the small-sample and narrow-panel limits.','Data work, later']],[7,70,60,27]),
 Spacer(1,8),
 box('Recommendation','Steps 1 to 4 are done and step 5 is drafted. Next: review the decision rule with my mentor and commit it as final before any Evo result exists, then run the Evo timing cell and agree GPU time with them. Rent a session rather than buying hardware. Until then, report the pilot as an evaluation-sensitivity example, not as a comparison of 6-mers with Evo.')]
doc.build(S)
print('built')
