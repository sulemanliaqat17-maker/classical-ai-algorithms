import contextlib
import importlib.util
import io
import pathlib
import re
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("level", ["easy", "medium", "hard", "evil"])
def test_sudoku_solution_is_valid(level):
    sudoku = load(ROOT / "sudoku-csp" / "sudoku.py")
    puzzle = ROOT / "sudoku-csp" / "puzzles" / f"{level}.txt"
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        sudoku.solve(str(puzzle))
    solved = out.getvalue().split("Solution:")[1]
    rows = [[int(n) for n in re.findall(r"\d", line)] for line in solved.splitlines()
            if len(re.findall(r"\d", line)) == 9][:9]
    full = set(range(1, 10))
    assert all(set(r) == full for r in rows)
    assert all(set(c) == full for c in zip(*rows))
    assert all({rows[r + i][c + j] for i in range(3) for j in range(3)} == full
               for r in (0, 3, 6) for c in (0, 3, 6))
    given = sudoku.read_board(str(puzzle))
    assert all(given[r][c] in (0, rows[r][c]) for r in range(9) for c in range(9))


def test_perfect_play_is_a_draw():
    r = subprocess.run([sys.executable, str(ROOT / "tic-tac-toe-minimax" / "tictactoe.py")],
                       capture_output=True, text=True, timeout=60)
    assert "Game ended in a Tie" in r.stdout
