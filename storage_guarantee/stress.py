"""Adversarial stress tests in continuous time with random rational parameters."""
import random
from fractions import Fraction as F
from resolution import local_max, ranges, certificate, kappa, weights, worst_case_width

def Q(lo, hi, den=12): return F(random.randint(int(lo*den), int(hi*den)), den)

def rand_period(allow_r_below_a=True):
    h = Q(F(1, 4), 5); a = random.choice([F(0), Q(0, 2)])
    r = Q(0 if allow_r_below_a else a, 5); p = max(a, Q(0, 5))
    D = r * h * Q(0, 1); I = a * h + (p - a) * h * Q(0, 1)
    return dict(h=h, I=I, D=D, a=a, r=r, p=p)

def split(total, lens, lo, hi):
    """random volumes x_k in [lo*len_k, hi*len_k] with the given total"""
    x = [lo * l for l in lens]; rest = total - sum(x)
    order = list(range(len(lens))); random.shuffle(order)
    room = [(hi - lo) * l for l in lens]
    for n, k in enumerate(order):
        others = sum(room[j] for j in order[n+1:])
        low = max(F(0), rest - others); high = min(room[k], rest)
        t = random.choice([low, high, low + (high - low) * Q(0, 1)])
        x[k] += t; rest -= t
    assert rest == 0
    return x

def random_chronology(periods):
    """list of (net inflow-minus-nothing) segments: net withdrawal of each segment"""
    seg = []
    for q in periods:
        m = random.randint(1, 5)
        cuts = sorted({F(0), q['h']} | {q['h'] * Q(0, 1, 24) for _ in range(m - 1)})
        lens = [b - a for a, b in zip(cuts, cuts[1:])]
        i = split(q['I'], lens, q['a'], q['p']); d = split(q['D'], lens, F(0), q['r'])
        seg += [y - x for x, y in zip(i, d)]
    return seg

def PMH_of(seg):
    cum = [F(0)]
    for s in seg: cum.append(cum[-1] + s)
    low = cum[0]; M = F(0)
    for c in cum: low = min(low, c); M = max(M, c - low)
    return max(cum), M, cum[-1] - min(cum)

def extremal_part(q, final):
    """two-segment chronology of one period with the extreme part at the end (final) or start"""
    e, l = local_max(q); h = q['h']
    inJ = min(q['D'], q['r'] * l); flow = max(q['a'] * l, q['I'] - q['p'] * (h - l))
    for ln, i, d in ((l, flow, inJ), (h - l, q['I'] - flow, q['D'] - inJ)):
        if ln == 0: assert i == 0 and d == 0
        else: assert q['a'] * ln <= i <= q['p'] * ln and 0 <= d <= q['r'] * ln, 'extremal chronology not admissible'
    part, other = inJ - flow, (q['D'] - inJ) - (q['I'] - flow)
    assert part == e
    return [other, part] if final else [part, other]

def t_bounds(n_data=6000, n_chron=40):
    viol = 0; checks = 0
    for _ in range(n_data):
        ps = [rand_period() for _ in range(random.randint(1, 5))]
        z = ranges(ps)
        for _ in range(n_chron):
            P, M, H = PMH_of(random_chronology(ps)); checks += 1
            viol += not (z['PB'] <= P <= z['Ph'] and z['MB'] <= M <= z['Mh'] and z['HB'] <= H <= z['Hh'])
    return checks, viol

def t_attain(n=6000):
    """build an explicit admissible chronology that reaches Mh"""
    bad = 0
    for _ in range(n):
        ps = [rand_period() for _ in range(random.randint(1, 5))]
        z = ranges(ps); const = [q['D'] - q['I'] for q in ps]
        loc = [local_max(q)[0] for q in ps]
        cands = [(loc[j], j, j) for j in range(len(ps))]
        cands += [(local_max(ps[i])[0] + sum(const[i+1:k]) + loc[k], i, k) for i in range(len(ps)) for k in range(i+1, len(ps))]
        val, i, k = max(cands)
        seg = []
        for j, q in enumerate(ps):
            if i == k == j:
                e, l = local_max(q)       # a part placed at the start of the period attains the local maximum
                seg += extremal_part(q, False)
            elif j == i: seg += extremal_part(q, True)
            elif j == k: seg += extremal_part(q, False)
            else: seg.append(const[j])
        bad += not (val == z['Mh'] == PMH_of(seg)[1])
    return n, bad

def common_periods(hs, a, r, p, zero=True):
    out = []
    for h in hs:
        if zero:
            c = a if a > 0 else F(0)
            out.append(dict(h=h, I=c*h, D=c*h, a=a, r=r, p=p))
    return out

def t_weights(n=6000):
    """Theorem 5 with period-dependent bounds: upper bound on random totals, exact attainment"""
    bad_att = viol = 0
    for _ in range(n):
        m = random.randint(1, 6); ps = []
        for _ in range(m):
            a = random.choice([F(0), Q(0, 2)]); r = a + Q(0, 4); p = a + Q(0, 4)
            ps.append(dict(h=Q(F(1, 4), 6), a=a, r=r, p=p))
        bound = worst_case_width(ps)
        for _ in range(8):
            data = [dict(q, I=q['a']*q['h'] + (q['p']-q['a'])*q['h']*Q(0, 1), D=q['r']*q['h']*Q(0, 1)) for q in ps]
            z = ranges(data); viol += z['Mh'] - z['MB'] > bound
        w = weights(ps); top = sorted(range(m), key=lambda j: w[j], reverse=True)[:2]
        data = []
        for j, q in enumerate(ps):
            u = q['r'] - q['a']
            if j in top and u + q['p'] > 0:
                l = q['p'] * q['h'] / (u + q['p']); V = q['r'] * l
                if u == 0: V = q['a'] * q['h']
            else:
                V = q['a'] * q['h']
            data.append(dict(q, I=V, D=V))
        z = ranges(data); bad_att += not (z['MB'] == 0 and z['Mh'] == bound)
    return n, bad_att, viol

def t_fixed_demand(n=6000):
    """Corollary 6: a = 0, prescribed demand; deficit allowed between the two controlling periods"""
    bad = inside = 0
    while inside < n:
        m = random.randint(2, 6); hs = [Q(F(1, 4), 6) for _ in range(m)]
        r = Q(F(1, 4), 4); p = Q(F(1, 4), 4); k = kappa(0, r, p)
        order = sorted(range(m), key=lambda j: hs[j], reverse=True); i, j = sorted(order[:2])
        W = r * p * (hs[i] + hs[j]) / (r + p)
        B = sum(hs[i+1:j]); O = sum(hs) - hs[i] - hs[j] - B
        hi = W + r * B + min(p, r) * O
        D = W + (hi - W) * Q(0, 1); rest = D - W
        DB = min(rest, r * B); DO = rest - DB
        data = []
        for t, h in enumerate(hs):
            if t in (i, j): V = r * p * h / (r + p); I, Dj = V, V
            elif i < t < j: Dj = DB * h / B; I = F(0)
            else: Dj = DO * h / O if O else F(0); I = Dj
            data.append(dict(h=h, I=I, D=Dj, a=0, r=r, p=p))
        z = ranges(data); inside += 1
        bad += not (sum(q['D'] for q in data) == D and z['Mh'] - z['MB'] == k * (hs[i] + hs[j]))
    return inside, bad

def t_certificate(n=6000, n_chron=30):
    """PASS: no random chronology fails; FAIL: no random chronology succeeds; both thresholds are tight"""
    bad = 0; seen = {'PASS': 0, 'FAIL': 0, 'INDETERMINATE': 0}
    def supplied(S0, K, E, seg):
        s = S0
        for x in seg:
            s = min(K, s - x)
            if s < 0: return False
        return s >= E
    for _ in range(n):
        ps = [rand_period(False) for _ in range(random.randint(1, 4))]
        z = ranges(ps); net = sum(q['D'] - q['I'] for q in ps)
        K = max(F(0), max(z['Mh'], z['Hh']) * Q(0, F(3, 2))); S0 = K * Q(0, 1); E = random.choice([F(0), Q(0, 1)])
        if random.random() < .35:
            S0 = max(z['Ph'], net + E, F(0)); K = max(z['Mh'], z['Hh'] + E, S0)
        c = certificate(ps, S0, K, E); seen[c['verdict']] += 1
        res = [supplied(S0, K, E, random_chronology(ps)) for _ in range(n_chron)]
        if c['verdict'] == 'PASS': bad += not all(res)
        if c['verdict'] == 'FAIL': bad += any(res)
    return n, bad, seen

def t_budget(Tmax=22, Nmax=6):
    """Corollary 7: smallest h1+h2 with N integer period lengths summing to T"""
    def parts(T, N, cap):
        if N == 1:
            if 1 <= T <= cap: yield (T,)
            return
        for x in range(min(cap, T-N+1), 0, -1):
            for rest in parts(T-x, N-1, x): yield (x,) + rest
    cases = bad = 0
    for N in range(2, Nmax+1):
        for T in range(N, Tmax+1):
            best = min(sum(c[:2]) for c in parts(T, N, T)); q, s = divmod(T, N)
            cases += 1; bad += best != 2*q + min(s, 2)
    return cases, bad

if __name__ == '__main__':
    random.seed(2026)
    print('S1 random continuous chronologies against the six bounds: checks %d, violations %d' % t_bounds())
    print('S2 explicit extremal chronology reaching Mh: cases %d, failures %d' % t_attain())
    print('S3 Theorem 5, period-dependent bounds: grids %d, attainment failures %d, upper-bound violations %d' % t_weights())
    print('S4 Corollary 6, prescribed demand: cases %d, failures %d' % t_fixed_demand())
    n, bad, seen = t_certificate()
    print('S5 verdict certificate: cases %d, contradictions %d, verdicts %s' % (n, bad, seen))
    print('S6 Corollary 7, integer observation budget: cases %d, disagreements %d' % t_budget())
