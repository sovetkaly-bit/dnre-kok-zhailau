import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Serif'})
D=762700.0; T=151*86400.0; r=1.5*D/T
h=np.logspace(np.log10(1/24),np.log10(31),300)
fig,ax=plt.subplots(figsize=(6,3.8))
for lab,p,ls,c in (('p unbounded',None,'-','#0072B2'),('p = 3D/T',3*D/T,'--','#D55E00'),('p = 2D/T',2*D/T,'-.','#009E73'),('p = D/T',D/T,':','#000000')):
    k=r if p is None else r*p/(r+p)
    ax.loglog(h,2*k*h*86400/1000,ls=ls,color=c,label=lab)
for S,t in ((234590,'234,590 m³'),(23459,'10% of 234,590 m³')):
    ax.axhline(S/1000,color='0.5',lw=.8); ax.text(0.045,S/1000*1.12,t,fontsize=8)
ax.set_xlabel('Data period h (days)'); ax.set_ylabel('Bound 2κh on capacity range (10³ m³)'); ax.legend(frameon=False,fontsize=8,loc='lower right')
fig.tight_layout(); fig.savefig('fig3.png',dpi=300)
for p in (None,3*D/T,2*D/T,D/T):
    k=r if p is None else r*p/(r+p)
    print('p',None if p is None else round(p*T/D), [round(2*k*d*86400) for d in (31,10,1,1/24)], 'h10% days',round(23459/(2*k)/86400,2),'h100% days',round(234590/(2*k)/86400,1))
