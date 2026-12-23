from fractions import Fraction
import unittest
from dataclasses import replace
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from recursive_ai import Project, solve, schedule


def values(r):
    return (r.A.value, r.B.value, r.One.value, r.R.value)


class Examples(unittest.TestCase):
    def test_figure_one(self):
        p = Project()
        r = solve(p)
        self.assertEqual(values(r), (192, 792, 1056, 1107))
        self.assertEqual((r.premium, r.lift), (315, Fraction(315, 792)))
        self.assertEqual([(x.n, x.J, x.D, x.S, x.cuts()) for x in r.R.plans],
                         [(8, 2, 55, 137, (2, 5)), (8, 3, 53, 139, (2, 4, 6))])
        self.assertEqual([schedule(p, x)[-1].start for x in r.R.plans], [83, 87])
        self.assertEqual([x.cuts() for x in r.One.plans], [(3,)])

    def test_locked(self):
        p = Project(48, 48, f=0, locked=True)
        r = solve(p)
        self.assertEqual(values(r), (48, 124, 124, 124))
        fixed, upgrade = r.R.plans
        self.assertEqual((fixed.D, upgrade.D, fixed.S, upgrade.S), (14, 8, 34, 34))
        self.assertEqual(set(upgrade.patterns()), {(1,), (2,)})
        for i in (0, 1):
            cal = schedule(p, upgrade, i)
            self.assertEqual(sum(x.end - x.start for x in cal if x.activity == "locked"), 6)
        with self.assertRaises(IndexError):
            upgrade.cuts(2)

    def test_minima(self):
        for c, optima, expected, paths in [
            (231, (231, 1026, 1404, 1540), [(9, 3, 59), (10, 3, 72), (10, 4, 69)], 4),
            (232, (232, 1032, 1413, 1551), [(10, 3, 72), (10, 4, 69)], 2)
        ]:
            r = solve(Project(c, c, f=1, d=3, locked=True))
            self.assertEqual(values(r), optima)
            self.assertEqual([(x.n, x.J, x.D) for x in r.R.plans], expected)
            self.assertEqual(sum(x.count for x in r.R.plans), paths)

    def test_gaps(self):
        r = solve(Project(65, 65, f=2, d=20, q=0))
        self.assertEqual([x.D for x in r.R.plans], [16, 20])

    def test_slack(self):
        for locked in (False, True):
            p = Project(14, 17, q=0, f=1, d=3, locked=locked)
            self.assertEqual(values(solve(p)), (14, 27, 30, 30))
            self.assertEqual(values(solve(replace(p, C=17))), (17, 36, 36, 36))

    def test_exact_gain(self):
        p = Project(109, 109, g="1/9", q=0, f=0, d=0)
        # Appendix A gives 1316 for the four-cut cap, not unrestricted R.
        self.assertEqual(values(solve(p)), tuple(Fraction(x, 9) for x in (981, 1144, 1235, 1320)))
        self.assertEqual(solve(p).R.plans[0].J, 5)

    def test_empty_and_control(self):
        p = Project(1, 3)
        r = solve(p)
        self.assertEqual(values(r), (1, 1, 1, 1))
        self.assertEqual([x.activity for x in schedule(p, r.R.plans[0])], ["idle", "science"])
        p = Project(192, 192, eta=0, f=0, d=0)
        r = solve(p)
        self.assertEqual(r.premium, 0)
        self.assertEqual(sum(x.count for x in r.R.plans), 2 ** (r.B.plans[0].n - 1))

    def test_validation(self):
        for bad in (dict(C=0), dict(T=191), dict(C=True), dict(eta=2), dict(f=-1),
                    dict(g=0), dict(q=1), dict(locked=1), dict(g="1/0")):
            with self.assertRaises(ValueError):
                Project(**bad)
