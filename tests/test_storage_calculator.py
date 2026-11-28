"""Калькулятор storage_guarantee: пропуск данных не заменяется значением, недопустимые суммы отклоняются."""
import pathlib
import subprocess
import sys

DIR = pathlib.Path(__file__).resolve().parents[1] / 'storage_guarantee'
HEADER = 'name,h,I,D,a,r,p\n'


def run(tmp_path, row, s0='1', k='20'):
    path = tmp_path / 'periods.csv'
    path.write_text(HEADER + row + '\n', encoding='utf-8')
    return subprocess.run([sys.executable, str(DIR / 'calculator.py'), str(path), '--S0', s0, '--K', k],
                          capture_output=True, text=True)


def test_missing_value_is_not_assumed(tmp_path):
    out = run(tmp_path, 'X,10,5,,0,1,1')
    assert out.returncode == 2 and 'D is missing' in out.stdout


def test_inadmissible_totals_are_rejected(tmp_path):
    out = run(tmp_path, 'X,10,50,5,0,1,1')
    assert out.returncode == 2 and 'not admissible' in out.stdout


def test_three_verdicts(tmp_path):
    # u = v = 1, h = 10, I = D = 5: local maximum 5
    assert 'VERDICT: PASS' in run(tmp_path, 'X,10,5,5,0,1,1', s0='5', k='10').stdout
    assert 'VERDICT: INDETERMINATE' in run(tmp_path, 'X,10,5,5,0,1,1', s0='4', k='10').stdout
    assert 'VERDICT: FAIL' in run(tmp_path, 'X,10,0,5,0,1,1', s0='4', k='10').stdout


def test_degenerate_cases(tmp_path):
    # zero weights and a single period: nothing can fluctuate
    assert 'VERDICT: PASS' in run(tmp_path, 'X,10,0,0,0,0,0', s0='0', k='0').stdout
    # required end storage above the capacity can never be met
    out = run(tmp_path, 'X,10,5,5,0,1,1', s0='5', k='10')
    assert 'VERDICT: PASS' in out.stdout
    path = tmp_path / 'periods.csv'
    out = subprocess.run([sys.executable, str(DIR / 'calculator.py'), str(path), '--S0', '5', '--K', '10', '--E', '11'],
                         capture_output=True, text=True)
    assert 'VERDICT: FAIL' in out.stdout and 'end storage below E' in out.stdout


def test_unbounded_refill_uses_supremum(tmp_path):
    # h = r = I = D = 1, a = 0, no refill bound: the supremum is 1
    out = run(tmp_path, 'X,1,1,1,0,1,', s0='1', k='1')
    assert 'required capacity               = 1.0' in out.stdout and 'VERDICT: PASS' in out.stdout
