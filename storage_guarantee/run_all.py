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
    'fixed.py': ['fixed seasonal demand: inside condition 28 disagreements 0 | upper-bound violations 0'],
    'scenario.py': ['[469742, 151530, 15153, 631]', '[187897, 60612, 6061, 253]', 'min equal periods 98', 'R* = 190675', 'R* = 429019', '43915'],
}

def main():
    failed = []
    for name, lines in EXPECTED.items():
        run = subprocess.run([sys.executable, name], cwd=HERE, capture_output=True, text=True)
        missing = [x for x in lines if x not in run.stdout]
        ok = run.returncode == 0 and not missing
        print(('OK   ' if ok else 'FAIL ') + name, flush=True)
        if not ok:
            failed.append(name)
            print(run.stdout, run.stderr, 'не найдено:', missing)
    return 1 if failed else 0

if __name__ == '__main__':
    sys.exit(main())
