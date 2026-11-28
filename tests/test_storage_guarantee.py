"""Полный прогон проверок каталога storage_guarantee (около минуты)."""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_storage_guarantee_checks():
    run = subprocess.run([sys.executable, str(ROOT / 'storage_guarantee' / 'run_all.py')],
                         capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
