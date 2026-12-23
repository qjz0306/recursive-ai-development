"""Exact finite-project checks. Run with Python 3.10+ and assertions enabled.

Version 3. No external inputs, third-party packages or floating-point comparisons are needed.
A route is a nonnegative release count and a set of cuts after completed jobs.
The empty route is included. Work and science use separate units in the tables.
"""
import argparse
import hashlib
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from math import ceil
from pathlib import Path
from statistics import median
from typing import NamedTuple

if not __debug__:
    raise SystemExit("Please run without -O or PYTHONOPTIMIZE.")


@dataclass(frozen=True)
class Project:
    C: int
    H: int = 0
    q: int = 0          # 0 = none, 2 = 2i, -5 = 5i^2 (cumulative)
    f: int = 0
    d: int = 0
    locked: bool = False
    e: int = 2          # twice eta

    def validation(self, i):
        return self.q * i if self.q >= 0 else -self.q * i * i


class Plan(NamedTuple):
    n: int
    J: int
    D: int
    S: int             # science actions
    Z: int             # sum of version numbers on those actions
    mask: int          # bit m marks a cut after job m

    @property
    def cuts(self):
        return tuple(m for m in range(1, self.n) if self.mask >> m & 1)


def routes(p):
    """Enumerate all physically feasible canonical routes by depth-first search.

    Science output at gain g is S + g Z. Build the science-loss sum as jobs
    are added in the open case. A locked wait changes all the earlier terms,
    so tabulate the sum by endpoint and total number of cuts for that case.
    """
    deadline = p.C + p.H
    max_jobs = 0
    while (max_jobs + 1) * (max_jobs + 2) <= 2 * p.C:
        max_jobs += 1                    # c(m,i) >= i for 0 <= eta <= 1
    Q = [p.validation(i) for i in range(max_jobs + 1)]
    work = [[(2*i*i + p.e*m + 1) // (2 + p.e*m) for m in range(i)]
            for i in range(max_jobs + 1)]
    if p.locked:
        loss = [[sum(max(0, Q[i] + p.d*j - p.H) for i in range(1, n+1))
                 for j in range(n+1)] for n in range(max_jobs+1)]

    stack = [(0, 0, 0, 0, 0, 0)]         # n, developer, J, D, mask, open loss
    while stack:
        n, m, j, bill, mask, penalty = stack.pop()
        if bill > p.C or bill + Q[n] + p.d*j > deadline:
            continue                     # a descendant cannot restore feasibility
        if p.locked:
            science = p.C - bill - max(0, p.d*j - p.H)
            weighted = n*(p.C-bill) - loss[n][j]
        else:
            science = p.C - bill
            weighted = n*science - penalty
        yield Plan(n, j, bill, science, weighted, mask)
        if n == max_jobs:
            continue
        i = n + 1
        stack.append((i, m, j, bill + work[i][m], mask,
                      penalty + max(0, Q[i] + p.d*j - p.H)))
        if n:
            stack.append((i, n, j+1, bill + work[i][n] + p.f, mask | (1 << n),
                          penalty + max(0, Q[i] + p.d*(j+1) - p.H)))


def replay(p, r):
    """Build a literal calendar, then take the latest affordable science slots."""
    slots = []                            # -1 = active work, -2 = locked
    dev = 0
    for i in range(1, r.n + 1):
        if i - 1 in r.cuts:
            dev = i - 1
            slots.extend([-1] * p.f)
            slots.extend([-2 if p.locked else dev] * p.d)
        work = ceil(F(i*i) / (1 + F(p.e, 2)*dev))
        slots.extend([-1] * work)
        slots.extend([i-1] * (p.validation(i) - p.validation(i-1)))
    assert len(slots) <= p.C + p.H
    slots.extend([r.n] * (p.C + p.H - len(slots)))
    bill = slots.count(-1)
    assert 0 <= bill <= p.C
    used = [s for s in reversed(slots) if s >= 0][:p.C-bill]
    assert (bill, len(used), sum(used), len(r.cuts)) == (r.D, r.S, r.Z, r.J)

    # Theorem 1. Check each increment, including the initial rate, on the
    # calendar itself. A slot marked by version v earns all increments i <= v.
    for i in range(r.n + 1):
        z = r.J if p.locked else sum(m < i for m in r.cuts)
        time_cap = p.C + p.H - bill - p.validation(i) - p.d*z
        joint_cap = min(p.C - bill, time_cap)
        assert sum(v >= i for v in slots) == time_cap
        assert sum(v >= i for v in used) == joint_cap
        assert joint_cap == p.C - bill - max(0, p.validation(i) + p.d*z - p.H)
        if p == Project(14, 3, 0, 1, 3) and r.cuts == (1,) and i == 1:
            assert (time_cap, joint_cap) == (13, 10)


def solve(p, gains):
    """Reuse routes across gains. Each score is in units of 1/g.denominator."""
    vals = [[p.C*b, 0, 0, 0] for a, b in gains]
    winners = [[] for _ in gains]
    count = 0
    for r in routes(p):
        count += 1
        for (a, b), v, opt in zip(gains, vals, winners):
            score = b*r.S + a*r.Z
            if r.J == 0 and score > v[1]:
                v[1] = score
            if r.J <= 1 and score > v[2]:
                v[2] = score
            if score > v[3]:
                v[3] = score
                opt.clear()
            if score == v[3]:
                opt.append(r)
    for v, opt in zip(vals, winners):
        assert v == sorted(v) and opt
        opt.sort()
        for r in opt:
            replay(p, r)
    return count, list(zip(vals, winners))


def conflict_bands(p, gain):
    """Recover all open-left, closed-right target intervals using exact scores."""
    # Keep the best score at each *exact* resource pair before applying caps.
    exact = Counter()
    for r in routes(p):
        score = gain[1]*r.S + gain[0]*r.Z
        exact[r.J, r.D] = max(exact[r.J, r.D], score)
    levels = sorted(set(exact.values()))
    bands, left = [], 0
    for right in levels:
        pairs = [key for key, value in exact.items() if value >= right]
        jmin = min(j for j, b in pairs)
        bmin = min(b for j, b in pairs)
        if (jmin, bmin) not in pairs:
            if bands and bands[-1][1] == left:
                bands[-1] = (bands[-1][0], right)
            else:
                bands.append((left, right))
        left = right
    return bands


def signature(p, gain=(1,1)):
    return (f"C={p.C}, T={p.C+p.H}, q={p.q}, f={p.f}, d={p.d}, "
            f"mode={'locked' if p.locked else 'open'}, eta={F(p.e,2)}, "
            f"g={F(*gain)}")


def joint_check(p, max_j, max_bill, expected):
    # Only the unit-gain examples on pages 9 and 10 use this helper.
    best = max((r.S+r.Z, r) for r in routes(p)
               if r.J <= max_j and r.D <= max_bill)
    value, w = best
    assert value == expected
    replay(p, w)
    print(f"  caps J<={max_j}, D<={max_bill}, best={value}, "
          f"witness n={w.n}, J={w.J}, D={w.D}, cuts={w.cuts}")


def check_calendar_rows(p):
    # Independently check every displayed row of Figure 1, including B and One.
    rows = [(5, (), 55, 137, 792, 65, 127),
            (7, (3,), 50, 142, 1056, 70, 122),
            (8, (2,5), 55, 137, 1107, 83, 109),
            (8, (2,4,6), 53, 139, 1107, 87, 105)]
    for n,cuts,D,S,out,date,tail in rows:
        r, = (w for w in routes(p) if w.n == n and w.cuts == cuts)
        replay(p,r)
        release = r.D + p.validation(n) + p.d*r.J
        assert (r.D,r.S,r.S+r.Z,release,p.C+p.H-release) == (D,S,out,date,tail)
    print("  Figure 1: all four schedules, release dates and tail slots verified")


def examples():
    projects = [
        (Project(192, 0, 2, 3, 6), 6061, (192, 792, 1056, 1107)),
        (Project(231, 0, 2, 1, 3, True), 58290, (231, 1026, 1404, 1540)),
        (Project(232, 0, 2, 1, 3, True), 58717, (232, 1032, 1413, 1551)),
        (Project(48, 0, 2, 0, 6, True), 29, (48, 124, 124, 124)),
        (Project(65, 0, 0, 2, 20), 28, (65, 204, 205, 205)),
    ]
    for locked in [False, True]:
        projects += [(Project(14, 3, 0, 1, 3, locked), 8, (14, 27, 30, 30)),
                     (Project(17, 0, 0, 1, 3, locked), 8, (17, 36, 36, 36))]
    for p, size, expected in projects:
        count, [(v, plans)] = solve(p, [(1, 1)])
        assert count == size and tuple(v) == expected
        print(f"{signature(p)}, "
              f"{count} routes, A/B/One/R = {'/'.join(map(str,v))}")
        for r in plans:
            print(f"  n={r.n}, J={r.J}, D={r.D}, S={r.S}, cuts={r.cuts}")
        if p.C == 192:
            check_calendar_rows(p)
            joint_check(p, 2, 53, 1088)
        if p.C == 232:
            joint_check(p, 3, 69, 1550)
        if p.C == 65:
            assert {r.D for r in plans} == {16, 20}
            assert max(r.S+r.Z for r in routes(p) if r.J == 0 and r.D <= 10) == 180
            assert any(r.S+r.Z == 200 and r.J == 1 and r.D == 10 for r in routes(p))
    tests = [
        (Project(65, f=2, d=20), (1, 1), [(180, 200)]),
        (Project(109), (1, 9), [(1080, 1144), (1166, 1235),
                                (1236, 1261), (1287, 1288)]),
        (Project(192, d=24), (1, 1), [(382, 543), (561, 828), (842, 943),
                                      (954, 1031), (1034, 1064), (1088, 1095)]),
    ]
    for p, gain, reference in tests:
        bands = conflict_bands(p, gain)
        assert bands == reference
        print(f"{signature(p,gain)}, multiplier={gain[1]}, conflicts (left,right] = {bands}")
        if p.C == 109:
            values = [max(gain[1]*r.S+gain[0]*r.Z for r in routes(p) if r.J <= j)
                      for j in range(5)]
            assert values == [1144,1235,1261,1288,1316]
            print("  Appendix A, cap values L_0 to L_4:", values)


GAINS = ((1, 4), (1, 1), (4, 1))


def grid():
    settings = product((8, 12, 24, 48, 96, 192), (0, 12, 48), (0, 2, -5),
                       (0, 3, 9), ((0, False), (6, False), (6, True),
                                   (24, False), (24, True)))
    for C, H, q, f, (d, lock) in settings:
        batch = []
        for e in (0, 1, 2):
            p = Project(C, H, q, f, d, lock, e)
            _, result = solve(p, GAINS)
            batch.append((p, result))
        for i, gain in enumerate(GAINS):
            for p, result in batch:
                yield p, gain, result[i]


def run(directory):
    settings = ["id,C,H,q,f,d,locked,eta2,g_num,g_den,A,B,One,R"]
    patterns = ["id,n,J,D,S,Z,mask"]
    total = Counter()
    bins = Counter()
    lift, repeated = [], []
    for row, (p, (a, b), (v, opt)) in enumerate(grid(), 1):
        _, fixed, one, recursive = v
        params = (row, p.C, p.H, p.q, p.f, p.d, int(p.locked), p.e, a, b)
        settings.append(",".join(map(str, (*params, *v))))
        for r in opt:
            patterns.append(",".join(map(str, (row, *r))))
        triples = {(r.n, r.J, r.D) for r in opt}
        total["triples"] += len(triples)
        total["patterns"] += len(opt)
        if p.e == 0:
            total["controls"] += 1
            assert fixed == one == recursive
            continue
        lift.append(F(recursive-fixed, fixed))
        repeated.append(F(recursive-one, fixed))
        total["multiple"] += len(triples) > 1
        total["wins"] += recursive > fixed
        total["repeated"] += recursive > one
        jmin, bmin = min(r.J for r in opt), min(r.D for r in opt)
        if recursive > fixed:
            bins[min(jmin, 3)] += 1
        if all((r.J, r.D) != (jmin, bmin) for r in opt):
            total["conflict"] += 1
            total["strict_conflict"] += recursive > fixed
    assert len(settings)-1 == 7290 and len(lift) == 4860 and median(lift) == 0
    assert total == dict(controls=2430, patterns=9028, triples=7849, multiple=98,
                         wins=1816, repeated=755, conflict=38, strict_conflict=14), total
    assert bins == {1: 1061, 2: 434, 3: 321}
    print("Theorem 1: joint bounds verified for every increment in each replayed calendar.")
    print("7290 matched settings. 4860 with positive transfer.")
    print("Counts", dict(sorted(total.items())))
    print("Minimum J among strict wins (1, 2, 3+)", bins[1], bins[2], bins[3])
    for label, series, displayed in [("(R-B)/B", lift, "6.769766"),
                                     ("(R-One)/B", repeated, "1.383247")]:
        # Round only the final arithmetic mean to millionths of a percentage point.
        rounded = round(sum(series) * 100_000_000 / len(series))
        value = f"{rounded//1_000_000}.{rounded%1_000_000:06d}"
        assert value == displayed
        print("Mean", label, value + "%")
    if directory:
        directory.mkdir(parents=True, exist_ok=False)
    expected = {
        "settings.csv": "aeaf74566c39c377bba33ac0b7001168d80fb01e437c7ab61491909b51bf8953",
        "patterns.csv": "d24f1f8cad17cce5cde2dca612bc870e335a5f8431af2a6a9a926a6450c058a5",
    }
    for name, lines in [("settings.csv", settings), ("patterns.csv", patterns)]:
        raw = ("\n".join(lines) + "\n").encode("ascii")
        digest = hashlib.sha256(raw).hexdigest()
        assert digest == expected[name], name
        print(digest, name)
        if directory:
            (directory / name).write_bytes(raw)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", type=Path, metavar="NEW_FOLDER",
                        help="also write all cases and every canonical winner")
    args = parser.parse_args()
    examples()
    run(args.write)
    print("PASS")
