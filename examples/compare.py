"""After installing the package, run python examples/compare.py."""
from recursive_ai import Project, solve, schedule


for p in (Project(), Project(C=48, T=48, locked=True, f=0)):
    result = solve(p)
    print(f"C={p.C}  R-B={result.premium}  Lift={float(result.lift):.2%}")
    for label in ("A", "B", "One", "R"):
        opt = getattr(result, label)
        print(label, opt.value)
        for plan in opt.plans:
            for i, cuts in enumerate(plan.patterns()):
                calendar = schedule(p, plan, i)
                print(f"  n={plan.n} J={plan.J} D={plan.D} D/C={plan.D/p.C:.2%}"
                      f" cuts={cuts} final phase={calendar[-1]}")
