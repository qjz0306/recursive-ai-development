"""Physical replay of an optimal allocation, independent of the DP penalties."""

from dataclasses import dataclass
from .model import Project
from .solver import Allocation


@dataclass(frozen=True)
class Phase:
    start: int
    end: int
    activity: str
    context: str
    version: int
    job: int
    developer: int


def schedule(p: Project, plan: Allocation, index: int = 0) -> tuple[Phase, ...]:
    """One earliest-work, latest-science calendar per cut set, in [start,end)."""
    cuts = set(plan.cuts(index))
    spans = []
    t = dev = bill = 0

    def add(length, kind, job, version):
        nonlocal t, bill
        if length:
            spans.append((t, t + length, kind, job, version, dev))
            t += length
            if kind in ("work", "setup"):
                bill += length

    for i in range(1, plan.n + 1):
        if i - 1 in cuts:
            dev = i - 1
            add(p.f, "setup", i, i - 1)
            add(p.d, "locked" if p.locked else "open", i, i - 1)
        add(p.work(dev, i), "work", i, i - 1)
        add(p.validation(i) - p.validation(i - 1), "validation", i, i - 1)
    if bill != plan.D or t > p.T or bill > p.C or len(cuts) != plan.J:
        raise ValueError("Allocation incompatible with project")
    add(p.T - t, "tail", 0, plan.n)
    remaining = p.C - bill
    S = Z = 0
    result = []
    for left, right, kind, job, v, m in reversed(spans):
        if kind in ("setup", "work", "locked"):
            result.append(Phase(left, right, kind, kind, v, job, m))
            continue
        take = min(remaining, right - left)
        if take:
            result.append(Phase(right - take, right, "science", kind, v, job, m))
        if left < right - take:
            result.append(Phase(left, right - take, "idle", kind, v, job, m))
        remaining -= take
        S += take
        Z += v * take
    if (S, Z) != (plan.S, plan.Z):
        raise ValueError("Replayed actions disagree with allocation")
    return tuple(reversed(result))
