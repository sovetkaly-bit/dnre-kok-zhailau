"""Интервальный принцип вердикта: пост 14253 (Терисбутак, устье), 2020–2023.

Вход: results/Flow_Counts.csv (месяц, расход в сотых м3/с, число суток).
Пределы отбора здесь не нормативы; расчёт исследовательский.
"""
import csv
import math
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
QL_1968 = 0.140   # суточный минимум 1968 г. (Чигринец, Мазур, 2017, табл. 6)
QL_1951 = 0.056   # минимум 20–23.11.1951 по сведениям ГВК (печатная страница не сверена)
DEMANDS = [1250, 1742, 2700, 4303]  # м3/сут, по возрастанию
WINTER = {"01", "02", "03", "11", "12"}


def exact(x):
    """Точное десятичное значение: 0.140 → 7/50. None и бесконечность сохраняются."""
    if x is None or isinstance(x, Fraction) or x == math.inf:
        return x
    return Fraction(str(x))


def interval(ql, qu, rl, ru):
    """Интервал предела C = max(0, Q - R). None = граница не заявлена:
    без qL или rU принимается l = 0, без qU — u = +inf; без rL принимается rL = 0."""
    ql, qu, rl, ru = map(exact, (ql, qu, rl, ru))
    zero = Fraction(0)
    low = zero if ql is None or ru is None else max(zero, ql - ru)
    high = math.inf if qu is None else max(zero, qu - (zero if rl is None else rl))
    return low, high


def verdict(w, low, high):
    w, low, high = exact(w), exact(low), exact(high)
    if w < low:
        return "PASS"
    if w > high:
        return "FAIL"
    return "INDETERMINATE"


def load(path=HERE / "results" / "Flow_Counts.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        return [(r["month"], int(r["q_cents"]) / 100, int(r["days"])) for r in csv.DictReader(f)]


def summary(rows):
    years = sorted({m[:4] for m, _, _ in rows})
    winter = [(m, q, n) for m, q, n in rows if m[5:] in WINTER]
    ql_2020 = min(q for m, q, _ in winter if m.startswith("2020"))
    in_2023 = [(q, n) for m, q, n in winter if m.startswith("2023")]
    season = [(q, n) for m, q, n in winter if "2022-11" <= m <= "2023-03"]
    return {
        "days": sum(n for _, _, n in rows),
        "days_below_1968": sum(n for _, q, n in rows if q < QL_1968),
        "winter_days": sum(n for _, _, n in winter),
        "year_min": {y: min(q for m, q, _ in rows if m.startswith(y)) for y in years},
        "days_at_018": sum(n for _, q, n in rows if q == 0.18),
        "ql_winter_2020": ql_2020,
        "calendar_2023_below": (sum(n for q, n in in_2023 if q < ql_2020), sum(n for _, n in in_2023)),
        "season_2022_23_below": (sum(n for q, n in season if q < ql_2020), sum(n for _, n in season)),
    }


def thresholds():
    """(Отбор, W точно, пороги rU). Пороги округлены вниз до 4 знаков."""
    out = []
    for d in DEMANDS:
        w = Fraction(d, 86400)
        out.append((d, w, *(math.floor((exact(q) - w) * 10000) / 10000 for q in (QL_1968, QL_1951))))
    return out


if __name__ == "__main__":
    for key, value in summary(load()).items():
        print(key, value)
    target = HERE / "results" / "Interval_Verdict.csv"
    with open(target, "w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["demand_m3_day", "W_m3s", "rU_below_qL_0.140", "rU_below_qL_0.056", "verdict_rU_unknown"])
        for d, w, a, b in thresholds():
            low, high = interval(QL_1968, None, 0.0, None)
            row = [d, f"{float(w):.6f}", f"{a:.4f}", f"{b:.4f}", verdict(w, low, high)]
            out.writerow(row)
            print(row)
