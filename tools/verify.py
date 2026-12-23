"""Re-run the untouched v3 oracle, then compare independent DP decisions."""
import csv
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from collections import defaultdict
from fractions import Fraction

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from recursive_ai import Project, solve, schedule  # noqa: E402


def check(test, message):
    if not test:
        raise RuntimeError(message)


def rows(file):
    with file.open(encoding="ascii", newline="") as stream:
        for row in csv.DictReader(stream):
            yield tuple(map(int, row.values()))


def verify():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "regenerated"
        ref = ROOT / "replication"
        env = {**os.environ, "PYTHONOPTIMIZE": ""}
        proc = subprocess.run([sys.executable, "-B", str(ref / "replicate.py"), "--write", str(out)],
                              env=env, check=True, capture_output=True, text=True)
        check(proc.stdout.splitlines() == (ref / "output.txt").read_text().splitlines(),
              "v3 reference log mismatch")
        for name in ["settings.csv", "patterns.csv"]:
            data = (out / name).read_bytes()
            check(data == (ROOT / "results" / name).read_bytes(), name)
            print(name, hashlib.sha256(data).hexdigest())
        patterns = defaultdict(list)
        for pid, *record in rows(out / "patterns.csv"):
            patterns[pid].append(tuple(record))
        total = paths = triples = 0
        for pid, C, H, q, f, d, lock, e, a, b, *scores in rows(out / "settings.csv"):
            p = Project(C, C + H, Fraction(a, b), Fraction(e, 2), q, f, d, bool(lock))
            result = solve(p)
            actual = [x.value * b for x in (result.A, result.B, result.One, result.R)]
            check(actual == scores, (pid, scores, actual))
            found = []
            for option in result.R.plans:
                for idx, cuts in enumerate(option.patterns()):
                    mask = sum(1 << m for m in cuts)
                    found.append((option.n, option.J, option.D, option.S, option.Z, mask))
                    cal = schedule(p, option, idx)
                    check(cal[0].start == 0 and cal[-1].end == p.T and
                          all(x.end == y.start for x, y in zip(cal, cal[1:])), (pid, cuts))
                    value = sum((s.end - s.start) * (1 + p.g * s.version)
                                for s in cal if s.activity == "science")
                    check(value == result.R.value, (pid, cuts, value))
            check(sorted(found) == patterns.pop(pid), ("winning cut sets", pid))
            check(len(result.R.plans) == len({x[:3] for x in found}), ("duplicates", pid))
            total += 1
            triples += len(result.R.plans)
            paths += len(found)
        check(not patterns and (total, paths, triples) == (7290, 9028, 7849), "counts")
        print(f"PASS | {total} settings | {4*total} policy values | {paths} paths and calendars | "
              f"{triples} project-specific triples")


if __name__ == "__main__":
    verify()
