"""Tables and figure of the validation. Usage: python summarize.py results.csv [series.csv] [figure.png]"""
import csv, statistics as st, sys, collections

PLANS = [('season', 1), ('five', 5), ('ten', 10), ('fifteen', 15), ('daily', 151)]

def summary(path):
    rows = [r for r in csv.DictReader(open(path)) if r['year']]
    seasons = sorted({(r['basin'], r['season'], r['year']) for r in rows})
    print('test seasons: %d' % len(seasons))
    cal = [r for r in rows if r['bounds'] == 'calibrated']
    bad = {(r['basin'], r['season'], r['year']) for r in cal if int(r['violated_hours'])}
    print('calibrated bounds violated in %d of %d test seasons' % (len(bad), len(seasons)))
    print('calibrated rows: %d, certificate not computable (totals outside bounds): %d' % (len(cal), sum(r['verdict'] == '' for r in cal)))
    own = [r for r in rows if r['bounds'] == 'own season']
    print('valid-bound rows: %d, contained: %d, contradictions: %d' % (len(own), sum(int(r['contained']) for r in own), sum(int(r['contradiction']) for r in own)))
    out = []
    print('plan | values | n | M-MB median | M-MB max | Mh-M median | Mh-M max | Mh-MB median | universal median (shares of D)')
    for plan, n in PLANS:
        P = [r for r in own if r['plan'] == plan]
        f = lambda a, b: [float(r[a]) - float(r[b]) for r in P]
        under, over, width = f('M_over_D', 'MB_over_D'), f('Mh_over_D', 'M_over_D'), f('Mh_over_D', 'MB_over_D')
        row = (plan, n, len(P), st.median(under), max(under), st.median(over), max(over), st.median(width),
               st.median(float(r['universal_over_D']) for r in P))
        out.append(row)
        print('%s | %d | %d | %.4f | %.4f | %.4f | %.4f | %.4f | %.4f' % row)
    print('verdicts with valid bounds:', dict(collections.Counter(r['verdict'] for r in own)))
    print('post-protocol: medians by r = k D/T (k, plan, n, Mh-M, Mh-MB)')
    for k in ('1.0', '1.5'):
        for plan, n in PLANS:
            P = [r for r in own if r['plan'] == plan and r['k'] == k]
            print('k=%s | %s | %d | %.4f | %.4f' % (k, plan, len(P),
                  st.median(float(r['Mh_over_D']) - float(r['M_over_D']) for r in P),
                  st.median(float(r['Mh_over_D']) - float(r['MB_over_D']) for r in P)))
    admissible = [r for r in cal if r['verdict']]
    print('post-protocol: verdicts with violated bounds but admissible totals:', dict(collections.Counter(r['verdict'] for r in admissible)))
    combos = {(r['basin'], r['season'], r['year'], r['alpha'], r['k']): r['actually_supplied'] for r in own}
    print('post-protocol: combinations where the hourly series itself ran short: %d of %d' % (sum(v == '0' for v in combos.values()), len(combos)))
    return out

def violations(series_path):
    """exploratory (not part of the protocol): were calibrated bounds broken from below or from above?"""
    from validate_real import load, season_values, SEASONS
    data = load(series_path)
    for basin, series in sorted(data.items()):
        for season, (m, d) in SEASONS.items():
            good = [(y, q) for y in sorted({t.year for t in series}) if (q := season_values(series, y, m, d)) is not None]
            n = len(good) // 2
            if n < 1: continue
            lo = min(min(q) for _, q in good[:n]); hi = max(max(q) for _, q in good[:n])
            for y, q in good[n:]:
                print('exploratory %s %s %d: hours below a = %d, above p = %d of %d' % (basin, season, y, sum(v < lo for v in q), sum(v > hi for v in q), len(q)))

def figure(rows, path):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    x = range(len(rows)); plt.rcParams['font.family'] = 'DejaVu Serif'
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=200)
    for col, label, color, marker, style in [(5, 'guarantee above actual, Mh − M', '#D55E00', 's', '--'),
                                           (3, 'actual above totals-only value, M − MB', '#0072B2', 'o', '-')]:
        vals = [max(r[col], 1e-5) for r in rows]
        ax.plot(x, vals, style, marker=marker, color=color, label=label, linewidth=2, markersize=7)
        for i, r in enumerate(rows):
            ax.annotate('%.3f' % r[col] if r[col] >= 5e-4 else '< 0.0005', (i, vals[i]), textcoords='offset points',
                        xytext=(0, 8 if col == 5 else -14), ha='center', fontsize=8)
    ax.set_yscale('log'); ax.set_ylim(5e-6, 2)
    ax.set_xticks(list(x), [str(r[1]) for r in rows]); ax.set_xlabel('Number of recorded values per 151-day season')
    ax.set_ylabel('Median difference, share of seasonal demand')
    ax.spines[['top', 'right']].set_visible(False); ax.grid(axis='y', alpha=.25); ax.legend(frameon=False, loc='lower left', fontsize=9)
    fig.tight_layout(); fig.savefig(path)

if __name__ == '__main__':
    rows = summary(sys.argv[1])
    if len(sys.argv) > 2: violations(sys.argv[2])
    if len(sys.argv) > 3: figure(rows, sys.argv[3])
