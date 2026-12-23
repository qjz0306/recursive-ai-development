# Recursive AI Development

**[▶ Open the interactive simulator](https://huggingface.co/spaces/Qjz0306/recursive-ai-development-simulator)** · Runs in your browser · No sign-in or GPU required

**If you have 1,000 GPU-hours, how many should you spend making your AI smarter?**

A better tool can help you do science. It can also help build an even better tool. The second benefit depends on how much time remains after setup and validation. This project computes the best split, shows every equally good allocation and reconstructs the work that fits before the deadline.

**GPU-hours are an analogy.** All results below are synthetic. A model unit has no measured conversion to GPU-hours, research papers or actual discoveries.

[Quick start](#quick-start) · [Model](web/model.md) · [API](docs/API.md) · [Reproduce all 7,290 settings](#reproduce-all-7290-settings) · [Cite](CITATION.cff)

![The 192-slot case. B earns 792, One earns 1,056, and two different recursive schedules each earn 1,107.](docs/calendar.svg)

## Isolate the effect of recursion

The team can always choose to stop. The four policies have the same time and compute limits. Each optimizes its own endpoint.

| Policy | Who builds upgrades? | Output at 192 | Upgrades | Adoptions | Development units |
|:--|:--|--:|--:|--:|--:|
| A | Nobody. Spend everything on science | 192 | 0 | 0 | 0 |
| B | Only the initial tool | 792 | 5 | 0 | 55 |
| One | At most one new developer | 1,056 | 7 | 1 | 50 |
| R | Any released tool | **1,107** | 8 | 2 | 55 |
| R | Any released tool | **1,107** | 8 | 3 | 53 |

**315 units (+39.77%)** come from allowing recursion. We compare R with B because B already uses every new version for science. One adoption accounts for 264 units. Repeated adoption contributes the final 51. Comparing R with A would count the value of ordinary upgrades too.

Both winning plans complete eight upgrades. Adopting versions **2 and 5** costs 55 units (28.65%). Adopting **2, 4 and 6** costs 53 (27.60%). A plan that combines the lower count with the lower bill cannot achieve 1,107. Imposing both ceilings reduces the maximum to 1,088. This is why the solver returns joint decisions.

## Quick start

Use Python 3.10 or newer from the repository root. The solver has no runtime dependencies outside the standard library.

```sh
python -m pip install .
python examples/compare.py
```

```python
from recursive_ai import Project, schedule, solve

p = Project(C=192, T=192, g=1, eta=1, q=2, f=3, d=6, locked=False)
r = solve(p)
print(r.R.value, r.premium, f"{float(r.lift):.2%}")  # 1107 315 39.77%
for plan in r.R.plans:
    print(plan.n, plan.J, plan.D, list(plan.patterns()))
    print(schedule(p, plan)[-1])   # final science segment of its first path
```

### Try the simulator locally

```sh
python -m pip install -r requirements.txt
python app.py
```

Open [localhost:7860](http://127.0.0.1:7860/). Select any strategy, choose a tied allocation, inspect the timeline and export the schedule. The [Hugging Face Space build](space/README.md) runs the same Python files inside the browser. No API key, GPU or database is required.

[Desktop preview](docs/desktop.jpg) · [Mobile preview](docs/mobile.jpg)

## When the best plan changes

- **48 slots, locked waits.** A switch saves six development units and blocks six slots. B and R both produce 124. A lower compute bill alone does not imply more science.
- **A deadline of 17.** With 14 units the recursive advantage is 3. With 17 it vanishes. Extra compute consumed the slack that made waiting affordable.
- **231 versus 232.** In the locked example the minima for bill and adoption count can coincide at 231. One more slot and unit separates them. At 232 the best joint caps of three adoptions and 69 units yield 1,550 versus an unrestricted 1,551.
- **65 slots.** Bills of 16 and 20 can both win while every intermediate bill loses. The project reports the exact set, never an interpolated interval.

See the [worked cases and original checks](replication/README.md). All costs are known, jobs succeed in order and there is a single active resource. The model does not cover parallel training, uncertain success or real-world transfer estimates.

## Reproduce all 7,290 settings

![Of 4,860 settings with positive transfer, 3,044 tie B, 1,061 gain with a single adoption sufficient, and 755 need multiple adoptions.](docs/grid.svg)

The 2,430 zero-transfer controls tie under B, One and R. Among the 4,860 settings with positive transfer, 1,816 strictly improve on B. The arithmetic mean of the per-project percentage gains is **6.769766%** across all 4,860, including ties. The median is zero. The mix of inputs determines these frequencies.

```sh
python -B replication/replicate.py --write fresh-results
python -B tools/verify.py
python -m unittest discover -s tests -v
python tools/charts.py
```

Use a new directory for each original export. The [untouched v3 program](replication/replicate.py) enumerates feasible cut patterns. The [independent solver](src/recursive_ai/solver.py) uses the block dynamic program and preserves every tied predecessor. The verifier re-runs the first, compares reference bytes, checks each of the four policy values in every project, and replays every winning recursive pattern returned by the second.

| Artifact | Records | How to read it |
|---|---:|---|
| [settings.csv](results/settings.csv) | 7,290 | Divide A, B, One and R by g_den. T = C + H |
| [patterns.csv](results/patterns.csv) | 9,028 | Each row is one R-optimal cut set. Bit m of mask means adopt version m |
| Joint allocations | 7,849 | Distinct (id, n, J, D) in patterns.csv. Multiple paths can share a row of decisions |

The counts describe **canonical cut sets**, with one representative schedule per cut set. The code does not claim to list every possible timing. The [reference log](replication/output.txt) contains SHA-256 checksums. Decisions use integer comparisons before display rounding.

Original software, documentation and graphics use [MIT](LICENSE). The [synthetic CSVs](results/LICENSE.txt) use CC BY 4.0, attributed to Jinze Qu (2026). Third-party runtime notices remain in effect.

## Research and credit

Jinze Qu. *When Should AI Tools Build Their Successors? The Value of Recursive Development Under Time and Compute Limits.* Working paper, version 3, 2026. Submitted to *Journal of Scheduling*. This release reports a model and synthetic computations. It makes no claim of acceptance or institutional endorsement.

The author formulated the question and comparison design and reviewed the manuscript. OpenAI ChatGPT and Codex provided substantial assistance with modelling, proof development and review, code, numerical verification, figures, literature work and writing. AI-assisted checks are internal. This repository contains the implementation and synthetic replication materials. It excludes the manuscript and editorial correspondence.

Use [CITATION.cff](CITATION.cff) to cite the software. [Reproducibility and release notes](docs/RELEASE.md) describe the evidence, version boundary and license status.
