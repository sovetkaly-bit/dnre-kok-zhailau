"""Extremal chronology, observation frontier and dimensionless design chart."""
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from fractions import Fraction as F
from resolution import kappa, ranges
from stress import extremal_part, PMH_of
from tables import D, Dm, MONTHS, plan, equal, daily_months, PLANS
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Serif','axes.spines.top':False,'axes.spines.right':False})
BLUE, ORANGE, GREY = '#0072B2', '#D55E00', '0.45'
r, p = F(3, 2)*Dm, 2*Dm
# A. extremal chronology: every monthly balance is zero, yet the range is 2*kappa*31
per = []
for name, h in MONTHS:
    V = r*p*h/(r+p) if name in ('Dec', 'Jan') else F(0)
    per.append(dict(h=F(h), I=V, D=V, a=F(0), r=r, p=p))
t = [F(0)]; x = [F(0)]; seg = []
for (name, h), q in zip(MONTHS, per):
    if name in ('Dec', 'Jan'):
        from resolution import local_max
        e, l = local_max(q); parts = extremal_part(q, final=(name == 'Dec'))
        lens = [h-l, l] if name == 'Dec' else [l, h-l]
    else:
        parts, lens = [F(0)], [F(h)]
    for ln, v in zip(lens, parts):
        t.append(t[-1]+ln); x.append(x[-1]+v); seg.append(v)
M = PMH_of(seg)[1]; assert M == ranges(per)['Mh'] == 2*kappa(0, r, p)*31
fig, ax = plt.subplots(figsize=(6.2, 3.5))
ax.plot([float(v) for v in t], [float(v)/1000 for v in x], color=ORANGE, lw=2, label='admissible chronology reaching Mh')
ax.plot([0, 30, 61, 92, 120, 151], [0]*6, color=BLUE, lw=2, ls='--', marker='o', ms=5, label='what month totals show (balance 0)')
for b in (30, 61, 92, 120): ax.axvline(b, color='0.85', lw=.8, zorder=0)
lo, hi = min(x)/1000, max(x)/1000
ax.annotate('', xy=(131, float(hi)), xytext=(131, float(lo)), arrowprops=dict(arrowstyle='<->', color='black'))
ax.text(129, float(hi)*0.62, f'required capacity\n{round(float(M)):,} m³', fontsize=8.5, va='center', ha='right')
ax.set_xticks([15, 45.5, 76.5, 106, 135.5], [m for m, _ in MONTHS]); ax.tick_params(axis='x', length=0)
ax.set_ylabel('Cumulative withdrawal minus inflow (10³ m³)'); ax.yaxis.label.set_size(8.5)
ax.set_ylim(float(lo)*1.25, float(hi)*1.9); ax.legend(frameon=False, fontsize=8, loc='upper left')
fig.tight_layout(); fig.savefig('figA.png', dpi=300); plt.close()
# B. frontier: best attainable worst-case range against number of recorded periods
n = np.arange(1, 152)
fig, ax = plt.subplots(figsize=(6.2, 3.8))
ax.step(n, [float(plan(equal(int(k))))/1000 for k in n], where='post', color=BLUE, lw=2, label='best integer-day division (frontier)')
marks = {'five calendar months': ('months', (7, 5)), 'months, December by days': ('+ Dec daily', (-62, 9)),
         'months, December and January by days': ('+ Jan', (-8, -16)),
         'months, three 31-day months by days': ('+ Mar', (2, 9)), 'ten half-months': ('half-months', (5, 7))}
for name, ls in PLANS:
    if name in marks:
        lab, off = marks[name]; y = float(plan(ls))/1000
        ax.plot(len(ls), y, 'o', color=ORANGE, ms=6, zorder=3)
        ax.annotate(lab, (len(ls), y), textcoords='offset points', xytext=off, fontsize=8)
ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlabel('Number of recorded periods in 151 days')
ax.set_ylabel('Worst-case capacity range (10³ m³)'); ax.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig('figB.png', dpi=300); plt.close()
# C. dimensionless design chart
n = np.arange(1, 41)
fig, ax = plt.subplots(figsize=(6.2, 3.6))
for ratio, ls, c, lab in ((0.25, ':', 'black', 'v/u = 0.25'), (1, '-.', '#009E73', 'v/u = 1'), (4, '--', ORANGE, 'v/u = 4'), (None, '-', BLUE, 'v/u → ∞')):
    k = 1 if ratio is None else ratio/(1+ratio)
    ax.plot(n, [k*(1 if m == 1 else 2/m) for m in n], ls=ls, color=c, marker='o', ms=2.5, label=lab)
ax.set_yscale('log'); ax.set_xlabel('Number of equal periods n'); ax.set_ylabel('Worst-case capacity range / (u T)')
ax.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig('figC.png', dpi=300); plt.close()
print('figures written; extremal Mh = %d' % round(float(M)))
