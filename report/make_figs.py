import matplotlib, pandas as pd
from pathlib import Path
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
plt.rcParams['font.family']='DejaVu Sans'
TEAL='#007F82'; BLUE='#3A5B85'; INK='#12293A'; GREY='#5B6B78'; ORANGE='#C9803D'; PURPLE='#7E5FA3'
ROOT=Path(__file__).resolve().parent.parent
OUT=str(ROOT/'report'/'figs')+'/'; Path(OUT).mkdir(exist_ok=True)
# Inputs are the committed results tables (run the scripts in baselines/ to regenerate them).
base=pd.read_csv(ROOT/'baselines'/'extra_baselines_results.csv')
pg=pd.read_csv(ROOT/'baselines'/'group_report_per_group.csv')
import shutil; shutil.copy(ROOT/'baselines'/'threshold_sweep.png',OUT+'sweep.png')
def clean(ax):
    for s in ('top','right'): ax.spines[s].set_visible(False)
    for s in ('left','bottom'): ax.spines[s].set_color('#9AA7B0')
    ax.tick_params(colors=GREY,labelsize=9); ax.yaxis.grid(True,color='#E6ECEF'); ax.set_axisbelow(True)

# Fig 1
fig,ax=plt.subplots(figsize=(6.6,3.1),dpi=220)
vals={'6-mer':[(100.0,'100.0%\n(90/90)'),(91.1,'91.1%\n(82/90)')],'Training-majority baseline':[(33.3,'33.3%\n(30/90)'),(30.0,'30.0%\n(27/90)')]}
w=0.34
for i,(k,v) in enumerate(vals.items()):
    for j,(y,lab) in enumerate(v):
        x=i+(-w/2-0.02 if j==0 else w/2+0.02)
        ax.bar(x,y,w,color=TEAL if j==0 else BLUE)
        ax.text(x,y+2,lab,ha='center',va='bottom',fontsize=8.5,fontweight='bold',color=INK)
ax.set_xticks(range(2)); ax.set_xticklabels(vals.keys(),fontsize=9.5,color=INK)
ax.set_ylim(0,125); ax.set_yticks(range(0,101,20)); ax.set_ylabel('Accuracy (%)',color=GREY,fontsize=9)
ax.bar(0,0,color=TEAL,label='Random split'); ax.bar(0,0,color=BLUE,label='Grouped split')
ax.legend(frameon=False,fontsize=9,loc='upper right',ncol=2)
clean(ax); fig.tight_layout(); fig.savefig(OUT+'fig1.png'); plt.close(fig)

# Fig 2: drop per assignment
six=base[base.method=='6-mer'].set_index('assignment')
reps=[f'repeat {k}' for k in range(1,11)]
drops=[round(six.loc['original','drop_pp'],1)]+[round(six.loc[r,'drop_pp'],1) for r in reps]
labels=['Original']+[str(k) for k in range(1,11)]
fig,ax=plt.subplots(figsize=(6.6,2.6),dpi=220)
cols=[INK]+[BLUE]*10
bars=ax.bar(range(11),drops,color=cols,width=0.65)
for i,v in enumerate(drops): ax.text(i,v+0.5,f'{v:.1f}',ha='center',fontsize=8.5,color=INK,fontweight='bold')
med=float(six.loc[reps,'drop_pp'].median())
ax.axhline(med,color=TEAL,ls='--',lw=1.2); ax.text(10.6,21.5,'dashed line: median of the ten repeats (5.6)',ha='right',fontsize=8.5,color=TEAL)
ax.set_xticks(range(11)); ax.set_xticklabels(labels,fontsize=9,color=INK)
ax.set_xlabel('Fold assignment (original split, then ten repeats)',color=GREY,fontsize=9)
ax.set_ylabel('Drop, random to grouped\n(percentage points)',color=GREY,fontsize=9)
ax.set_ylim(0,24); clean(ax); fig.tight_layout(); fig.savefig(OUT+'fig2.png'); plt.close(fig)

# Fig 3: group error rates
co,cr='6-mer: wrong, original grouped split','6-mer: % wrong, ten repeats'
gs=[dict(group=int(r.group),n=int(r.n),host=r.host,phage_genus=r.phage_genus,o=100*r[co]/r.n,r=r[cr]) for _,r in pg.iterrows() if r[co]>0 or r[cr]>0]
gs.sort(key=lambda g:-g['r'])
fig,ax=plt.subplots(figsize=(6.6,2.75),dpi=220)
import numpy as np
y=np.arange(len(gs))[::-1]
o=[g['o'] for g in gs]; r=[g['r'] for g in gs]
ax.barh(y+0.19,o,0.36,color=INK,label='Original grouped split')
ax.barh(y-0.19,r,0.36,color=BLUE,label='Ten repeated grouped splits')
for yy,a,b in zip(y,o,r):
    ax.text(a+1.5,yy+0.19,f'{a:.0f}%',va='center',fontsize=8,color=INK)
    ax.text(b+1.5,yy-0.19,f'{b:.0f}%',va='center',fontsize=8,color=INK)
ax.set_yticks(y); ax.set_yticklabels([f"Group {g['group']} · {g['phage_genus']}\n({g['n']} genome{'s' if g['n']>1 else ''}, {g['host']})" for g in gs],fontsize=8,color=INK)
ax.set_xlim(0,118); ax.set_xlabel('Share of held-out appearances classified wrongly (%)',color=GREY,fontsize=9)
ax.legend(frameon=False,fontsize=8.5,loc='lower right')
for s in ('top','right'): ax.spines[s].set_visible(False)
for s in ('left','bottom'): ax.spines[s].set_color('#9AA7B0')
ax.tick_params(colors=GREY,labelsize=8.5); ax.xaxis.grid(True,color='#E6ECEF'); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT+'fig3.png'); plt.close(fig)

# Fig 4: albums (conceptual)
fig,ax=plt.subplots(figsize=(6.6,2.1),dpi=220); ax.set_xlim(0,66); ax.set_ylim(0,20.5); ax.axis('off')
colmap={'A':TEAL,'B':BLUE,'C':ORANGE,'D':PURPLE}
def box(x,title,rows):
    ax.add_patch(FancyBboxPatch((x,3.3),14.5,12.2,boxstyle='round,pad=0.2,rounding_size=0.8',fc='#F6F9FA',ec='#C9D4DA',lw=0.8))
    ax.text(x+7.25,13.7,title,ha='center',fontsize=7.5,fontweight='bold',color=INK)
    for r,row in enumerate(rows):
        for c,ch in enumerate(row):
            cx=x+2.9+c*4.7; cy=9.6-r*3.9
            ax.add_patch(Circle((cx,cy),1.55,fc=colmap[ch],ec='none')); ax.text(cx,cy-0.05,ch,ha='center',va='center',fontsize=7.5,color='white',fontweight='bold')
ax.text(1,18.6,'Mixed albums',fontsize=9.5,fontweight='bold',color=INK); ax.text(35,18.6,'Separate albums',fontsize=9.5,fontweight='bold',color=INK)
box(1,'Earlier examples',['ABC','DAB']); box(17,'Held-out examples',['ABC','DCD'])
box(35,'Earlier examples',['AAA','BBB']); box(51,'Held-out examples',['CCC','DDD'])
ax.text(1,0.6,'Familiar album patterns can recur.',fontsize=8,color=GREY); ax.text(35,0.6,'Different albums may be harder.',fontsize=8,color=GREY)
fig.tight_layout(pad=0.2); fig.savefig(OUT+'fig4.png'); plt.close(fig)
print('ok')
