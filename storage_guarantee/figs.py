import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from envelope_core import required_stock as R
D=762700.0; T=151*86400.0; Dm=D/T
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Serif'})
# Fig1: R*(a)
fig,ax=plt.subplots(figsize=(6,3.8))
a=np.linspace(0,0.18,400)
for k,ls,c in ((1,'-','#0072B2'),(1.5,'--','#D55E00'),(2,'-.','#009E73'),(3,':','#000000')):
    r=k*Dm; ax.plot(a,D*np.maximum(0,1-a/r)/1000,ls=ls,color=c,label=f'k = {k:g}')
for S,t in ((234590,'234,590 m³'),(183900,'183,900 m³')):
    ax.axhline(S/1000,color='0.5',lw=.8); ax.text(0.178,S/1000+8,t,ha='right',fontsize=8)
ax.set_xlabel('Guaranteed inflow a (m³/s)'); ax.set_ylabel('Guaranteeing storage R* (10³ m³)'); ax.legend(frameon=False); ax.set_xlim(0,.18); ax.set_ylim(0,800)
fig.tight_layout(); fig.savefig('fig1.png',dpi=300); plt.close()
# Fig2: regime map I/D vs p/(D/T), a=0, k=1.5
from matplotlib.colors import ListedColormap
S0=234590.0; r=1.5*Dm
x=np.linspace(0.3,2.0,341); y=np.linspace(0.3,4.0,371); Z=np.full((len(y),len(x)),np.nan)
for i,pm in enumerate(y):
    p=pm*Dm
    for j,im in enumerate(x):
        I=im*D
        if I>p*T: continue
        # concave piecewise-linear: evaluate breakpoints (float)
        pts=[0,D/r,T]; q=(p*T-I)/p
        if 0<=q<=T: pts.append(q)
        Rs=max(min(D,r*l)-max(0,I-p*(T-l)) for l in pts)
        Z[i,j]=2 if S0>=Rs else (0 if S0<max(0,D-I) else 1)
fig,ax=plt.subplots(figsize=(6,3.8))
ax.pcolormesh(x,y,Z,cmap=ListedColormap(['#D55E00','#F0E442','#0072B2']),vmin=0,vmax=2,shading='auto')
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color='#D55E00',label='FAIL'),Patch(color='#F0E442',label='INDETERMINATE'),Patch(color='#0072B2',label='PASS'),Patch(fc='white',ec='0.5',label='inadmissible (I > pT)')],fontsize=8,loc='lower center',bbox_to_anchor=(0.5,1.01),ncol=4,frameon=False,columnspacing=0.9,handlelength=1.2)
ax.set_xlabel('Seasonal free inflow I / D'); ax.set_ylabel('Peak inflow p / (D/T)')
fig.tight_layout(); fig.savefig('fig2.png',dpi=300); plt.close()
# cross-check float map against exact function
from fractions import Fraction as F
print(float(R(762700,F(3,2)*F(762700,151),151,0,int(1.25*762700),F(3,2)*F(762700,151))))
