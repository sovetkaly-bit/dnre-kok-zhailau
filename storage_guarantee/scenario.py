"""Reproduces the numbers of the illustrative scenario (assumptions, not norms or project data)."""
from fractions import Fraction as F
import math
from envelope_core import required_stock as R
T = F(151 * 86400)                      # 1 November - 31 March, seconds
D = F(151 * 2700 + 355000)              # m3
NOMINAL = (F(183900), F(234590))        # two documented nominal volumes, m3
INF = None

def a_star(k, S0):                      # Corollary 3: S0 >= D * max(0, 1 - a/r)
    return (k * D / T) * max(0, 1 - S0 / D)

def bound_2kh(k, p_factor, days):       # Theorem 4, a = 0; p = p_factor * D / T
    r = k * D / T
    kappa = r if p_factor is None else r * p_factor * D / T / (r + p_factor * D / T)
    return 2 * kappa * days * 86400

if __name__ == '__main__':
    print('D =', D)
    print('D - S0:', [int(D - s) for s in reversed(NOMINAL)])
    for k in (F(1), F(3, 2), F(2), F(3)):
        print('k', float(k), ['%.4f' % float(a_star(k, s)) for s in NOMINAL], 'D/r days', round(float(D / (k * D / T) / 86400), 1))
    print('75% usable, a* at k=1.5:', '%.4f' % float(a_star(F(3, 2), F(3, 4) * NOMINAL[1])))
    eps = NOMINAL[1] / 10
    for pf in (None, 3, 2, 1):
        row = [round(float(bound_2kh(F(3, 2), pf, F(h)))) for h in (F(31), F(10), F(1), F(1, 24))]
        limit = float(eps / bound_2kh(F(3, 2), pf, F(1)))
        print('p factor', pf, 'Table 3:', row, 'limit h (days) %.4f' % limit,
              'min equal periods', math.ceil(bound_2kh(F(3, 2), pf, F(151)) / eps))

    r = F(3, 2) * D / T
    I = F(5, 4) * D
    for pf in (F(3, 2), F(2)):
        need = R(D, r, T, 0, I, pf * D / T)
        print('I = 1.25D, p = %s D/T: R* = %d' % (float(pf), round(float(need))))
    print('guaranteed end storage (p = 1.5D/T):', round(float(min(NOMINAL[1] + I - D, NOMINAL[1] - R(D, r, T, 0, I, F(3, 2) * D / T)))))
