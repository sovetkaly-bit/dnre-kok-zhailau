"""Запуск всех проверок; код возврата 1, если ожидаемая строка результата не получена."""
import pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
EXPECTED = {
    'storage_guarantee_check.py': ['random cases 1500 of them with breakpoints on the grid 721 mismatches 0 []', 'floor-only closed form ok'],
    'ext.py': ['endstorage cases 1500 grid 632 mismatch 0', 'monotonicity violations 0'],
    'gen.py': ['time-varying mismatches 0 /4000', 'phase recursion mismatches 0 /1500', 'interval bound violations 0 over 3000 boxes'],
    'ex.py': ['PMH (1, 6, 6)', '1 6 True', '0 6 False', '1 5 False', 'sequent peak of series 4', 'constant coarse R* 6'],
    'res.py': ['Theorem 3 violations 0 over 1500 cases'],
    'grid.py': ['net-balance corollary: cases 1500 disagreements 0', 'separate totals vs net value: cases 3000 violations 0',
                'Theorem 5, grids with attainable switching points: cases 400 disagreements 0',
                'Theorem 5, upper bound on arbitrary grids: cases 400 violations 0'],
    'stress.py': ['S1 random continuous chronologies against the six bounds: checks 240000, violations 0',
                  'S2 explicit extremal chronology reaching Mh: cases 6000, failures 0',
                  'S3 Theorem 5, period-dependent bounds: grids 6000, attainment failures 0, upper-bound violations 0',
                  'S4 Corollary 6, prescribed demand: cases 6000, failures 0',
                  'S5 verdict certificate: cases 6000, contradictions 0',
                  'S6 Corollary 7, integer observation budget: cases 95, disagreements 0'],
    'mutants.py': ['mutants caught 5 of 5'],
    'tables.py': ['five calendar months | 5 | 62 | 268424 | 469742', 'ten half-months | 10 | 32 | 138542 | 242448',
                  'largest range, two largest weights: 298009', 'CERT p=2.0 D/T monthly totals MB 0 Mh 176153 Hh 88077 S0req 85236 Kreq 176154 PASS',
                  'Jan | 31 | 195726 | 156581 | 134212 | 88077 | -39145 | 85236 | 176154'],
    'calculator.py example_synthetic.csv --S0 234590 --K 234590': ['required capacity               = 176153.4', 'critical interval for Mh: end of Dec to start of Jan', 'VERDICT: PASS'],
    'scenario.py': ['[469742, 151530, 15153, 631]', '[187897, 60612, 6061, 253]', 'min equal periods 98', 'R* = 190675', 'R* = 429019', '43915'],
}

def main():
    failed = []
    for name, lines in EXPECTED.items():
        run = subprocess.run([sys.executable] + name.split(), cwd=HERE, capture_output=True, text=True)
        missing = [x for x in lines if x not in run.stdout]
        ok = run.returncode == 0 and not missing
        print(('OK   ' if ok else 'FAIL ') + name, flush=True)
        if not ok:
            failed.append(name)
            print(run.stdout, run.stderr, 'не найдено:', missing)
    return 1 if failed else 0

if __name__ == '__main__':
    sys.exit(main())
