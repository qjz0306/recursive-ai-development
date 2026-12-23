"""V3 §§5–6. Integer block DP with a compact graph for every tied cut set."""

from dataclasses import dataclass, field
from fractions import Fraction
from functools import lru_cache

from .model import Project


@dataclass(frozen=True)
class _Paths:
    count: int
    branches: tuple = ()

    def at(self, index):
        if not 0 <= index < self.count:
            raise IndexError("Cut pattern out of range")
        for cut, prefix in self.branches:
            if index < prefix.count:
                return prefix.at(index) + (cut,)
            index -= prefix.count
        return ()


_LEAF = _Paths(1)


@dataclass(frozen=True)
class Allocation:
    n: int
    J: int
    D: int
    S: int
    Z: int
    _paths: _Paths = field(repr=False)

    @property
    def count(self):
        return self._paths.count

    def cuts(self, index=0):
        """Zero-based index within this triple. No paths are truncated."""
        return self._paths.at(index)

    def patterns(self):
        for i in range(self.count):
            yield self.cuts(i)


@dataclass(frozen=True)
class Optimum:
    value: Fraction
    plans: tuple[Allocation, ...]


@dataclass(frozen=True)
class Result:
    A: Optimum
    B: Optimum
    One: Optimum
    R: Optimum

    @property
    def premium(self):
        return self.R.value - self.B.value

    @property
    def lift(self):
        return self.premium / self.B.value


def _blocks(p, N):
    """work[m][t] is the cost from job m+1 through t under developer m."""
    work = [[0] * (N + 1) for _ in range(N + 1)]
    losses = [[0] * (N + 1) for _ in range(N + 1)]
    for m in range(N):
        for t in range(m + 1, N + 1):
            work[m][t] = work[m][t - 1] + p.work(m, t)
        for t in range(1, N + 1):
            losses[m][t] = losses[m][t - 1] + max(0, p.validation(t) + p.d * m - p.H)
    return work, losses


def _endpoint(p, n, work, losses):
    """Return exact scaled scores, with all minimizing predecessors, at n."""
    a, b = p.g.as_integer_ratio()
    rate = b + a * n
    pred = {}
    values = []
    # Prefix cost at fixed terminal rate, not the rate at the prefix.
    prev = [0] + [rate * work[0][t] + (0 if p.locked else a * losses[0][t])
                  for t in range(1, n + 1)]
    for j in range(n):
        if j:
            row = [0] * (n + 1)
            loss = losses[j]
            for t in range(j + 1, n + 1):
                best, parents = None, []
                for m in range(j, t):
                    cost = prev[m] + rate * (work[m][t] + p.f)
                    if not p.locked:
                        cost += a * (loss[t] - loss[m])
                    if best is None or cost < best:
                        best, parents = cost, [m]
                    elif cost == best:
                        parents.append(m)
                row[t] = best
                pred[j, t] = parents
            prev = row
        # Locked waits displace even version-zero science when dJ > H.
        extra = b * max(0, j * p.d - p.H) + a * losses[j][n] if p.locked else 0
        values.append(p.C * rate - prev[n] - extra)
    return values, pred


def _recover(p, n, j, score, pred, work):
    """Group the minimizing path DAG by exact bill, not by min/max bill."""
    @lru_cache(None)
    def bills(k, t):
        if not k:
            return {work[0][t]: _LEAF}
        by_cost = {}
        for m in pred[k, t]:
            charge = work[m][t] + p.f
            for cost, prefix in bills(k - 1, m).items():
                by_cost.setdefault(cost + charge, []).append((m, prefix))
        return {d: _Paths(sum(path.count for _, path in branches), tuple(branches))
                for d, branches in by_cost.items()}

    a, b = p.g.as_integer_ratio()
    for D, paths in sorted(bills(j, n).items()):
        if D > p.C or D + p.validation(n) + j * p.d > p.T:
            raise ArithmeticError("An infeasible formal winner violates free stopping")
        S = p.C - D - (max(0, j * p.d - p.H) if p.locked else 0)
        Z, remainder = divmod(score - b * S, a)
        if remainder or not 0 <= Z <= n * S:
            raise ArithmeticError("Invalid science value")
        yield Allocation(n, j, D, S, Z, paths)
    bills.cache_clear()


def solve(p: Project) -> Result:
    """Optimize A, B, One and R independently. No exhaustive route search."""
    N = p.depth
    while N and N * (N + 1) // 2 + p.validation(N) > p.T:
        N -= 1
    work, losses = _blocks(p, N)
    den = p.g.denominator
    direct = Allocation(0, 0, 0, p.C, 0, _LEAF)
    # Free stopping (Lemma 2) excludes every infeasible *global* maximizer.
    limits = (0, 1, N)
    best = [den * p.C] * 3
    plans = [[direct] for _ in limits]
    for n in range(1, N + 1):
        scores, pred = _endpoint(p, n, work, losses)
        for j, value in enumerate(scores):
            winners = None
            for i, limit in enumerate(limits):
                if j > limit or value < best[i]:
                    continue
                if value > best[i]:
                    plans[i].clear()
                    best[i] = value
                if winners is None:
                    winners = list(_recover(p, n, j, value, pred, work))
                plans[i].extend(winners)
    return Result(Optimum(Fraction(p.C), (direct,)),
                  *(Optimum(Fraction(v, den), tuple(rows)) for v, rows in zip(best, plans)))
