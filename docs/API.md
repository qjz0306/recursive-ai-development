# Python and simulator API

Python 3.10 or later. Install from the repository root with `python -m pip install .`. The library itself uses only the standard library.

```python
from recursive_ai import Project, solve, schedule

p = Project(C=48, T=48, q=2, f=0, d=6, locked=True, g="1", eta="1")
answer = solve(p)
for item in answer.R.plans:
    print(item.n, item.J, item.D, item.S, item.count)
    for i, cuts in enumerate(item.patterns()):
        print(cuts, schedule(p, item, i)[-1])
```

### Project

`Project(C=192, T=192, g=1, eta=1, q=2, f=3, d=6, locked=False)` is immutable. Pass integers or exact strings such as `"1/9"` for rates. Floats use their decimal string representations. See the [input table and equations](../web/model.md). Deadlines are absolute. For grid slack H use T=C+H. Invalid settings raise ValueError.

### Results

- `solve(p)` returns a Result with A, B, One and R. Each Optimum has a rational `value` and a tuple of `plans`, sorted by (n,J,D). Ordering is for display only. The first row has no special status.
- `premium` and `lift` are fractions, the latter expressed as a ratio. Multiply by 100 for a percentage.
- An Allocation exposes `n` upgrades, `J` adoptions, `D` active development units including fees, `S` science actions and `Z` summed science version indices. Compute budget share with `D / p.C`.
- `count` is the number of optimal canonical cut sets for a row. Use `cuts(index=0)` to access one and `patterns()` to iterate them. Indices start at zero. Invalid path indices raise IndexError.
- `schedule(p, allocation, index=0)` returns Phase records for the matching project. Python intervals [start, end) use zero-based boundaries. Fields include activity (work, setup, locked, science, idle), context (work, setup, open, locked, validation, tail), latest released version, job and developer. The tail has job 0. Only science earns output. The UI and CSV label slots from 1 inclusive to T inclusive.

### Local HTTP

Run `python -m pip install -r requirements.txt`, then `python app.py`. Use `--port 7861` to change ports. GET /health reports service availability. POST /api/solve accepts JSON.

```json
{"project":{"C":192,"T":192,"g":"1","eta":1,"q":2,"f":3,"d":6,"locked":false},"policy":"R","plan":1,"path":0}
```

All fields are optional and default to the 192 example, policy R, plan 0 and path 0. Policy selects which rows to return, without changing the four optima. The example selects the second R row. The response contains rational strings in values, premium and lift, all selected-policy triples in plans with S and path count, the selected cuts, release time and its complete calendar.

For predictable CPU use the web service caps C and f at 1,000, T and d at 2,000 and g at 4. Use positive decimal gains or fractions with up to six decimal or denominator digits. The UI starts the gain slider at 0.01. Reference validations are a menu, never an arbitrary fitted curve. Inputs outside the original grid are illustrative. The API accepts at most 2,048 bytes per JSON request. Invalid inputs return HTTP 400. The process keeps a bounded memory cache, writes no project database and calls no model API.

### Deployment

The [Space card](../space/README.md) documents the static WebAssembly build. Run `python tools/space.py --out ../space-build` to export the same source tree to a **new** folder. Rebuild after changing any shared file. Run `python tools/space.py --check --compare ../space-build` to detect drift.
