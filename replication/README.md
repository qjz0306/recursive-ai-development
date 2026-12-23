# Reproducing the finite-calendar results in Version 3

Run the following in this directory with Python 3.10 or newer, keeping assertions enabled. The program uses only the standard library and makes no network requests. It ignores all files in this folder, including the reference log.

```sh
python -B replicate.py
```

The last line should be **PASS**. The included `output.txt` gives the expected results and exact SHA-256 digests of both regenerated tables. For a full export, run this variant with a folder name that does not yet exist.

```sh
python -B replicate.py --write results
```

## Method and coverage

The script creates the full factorial design from constants. It branches on retaining the current developer or incurring a new adoption just before the next job. Each reachable node is also a possible endpoint, including the root. A prefix exceeding either limit cannot be repaired by extending it. The bound on job count follows from a work requirement of at least i for job i. Every feasible canonical route is scored for all three scientific gains. For every R-winning cut pattern the script also constructs the calendar explicitly, fills the latest eligible science slots and checks the resource bill and output. This checks the implementation within the paper's canonical model. The proof justifying that reduction is in the manuscript.

The log reports separate checks for the illustrative projects, including the fixed-deadline comparison in both waiting modes. For the small target-interval checks the script maximizes at each exact adoption and spending pair, then examines all distinct score levels. A level represents every target strictly above the previous level and up to and including itself. Touching conflict intervals merge. The multiplier is the denominator of the science gain, so a log interval of (1080, 1144] at multiplier 9 denotes targets y satisfying 1080 < 9y ≤ 1144.

## Table definitions

- `settings.csv` has 7,290 rows. The time horizon is C + H. The validation code q means no validation for 0, cumulative 2i for 2 and cumulative 5i² for −5. The fee f uses active compute. The wait d is open if locked = 0. The development parameter is eta2/2 and the science gain is g_num/g_den. Divide the four value columns A, B, One and R by g_den to obtain science output.
- `patterns.csv` contains 9,028 recursive winners. The key id joins to the project. Columns n, J, D are the endpoint, adoption count and active development bill including fees. Column S counts direct science actions. Z is the sum of the version indices used in these actions. Output is S + gZ. The integer mask has bit m set exactly when version m is adopted after job m. Deduplicate by (id,n,J,D) to obtain 7,849 project-specific triples.
- The positive-transfer subset has 4,860 projects. Compute percentages per project before taking the arithmetic mean, using the optimized B value as denominator. The script uses exact rational arithmetic and rounds the final displayed mean only.

The checksums refer to ASCII data with LF line endings and a final newline. They check repeatability of this implementation. The synthetic grid supplies no sampling probabilities or estimates for deployed AI systems.

## Reference checks

| C = T | Wait mode | Feasible routes | A | B | One | R | Winning (n, J, D) |
|---:|---|---:|---:|---:|---:|---:|---|
| 192 | Open | 6,061 | 192 | 792 | 1,056 | 1,107 | (8, 2, 55), (8, 3, 53) |
| 231 | Locked | 58,290 | 231 | 1,026 | 1,404 | 1,540 | (9, 3, 59), (10, 3, 72), (10, 4, 69) |
| 232 | Locked | 58,717 | 232 | 1,032 | 1,413 | 1,551 | (10, 3, 72), (10, 4, 69) |

All three examples have full transfer, unit scientific gain and cumulative validation 2i. The open example has f = 3 and d = 6. Both locked examples have f = 1 and d = 3.

| Positive-transfer projects | Count |
|---|---:|
| R exceeds B | 1,816 |
| R exceeds One | 755 |
| Multiple winning triples | 98 |
| Incompatible minimum adoption count and minimum bill at the optimum | 38 |
| Incompatible minima and R exceeds B | 14 |

## Joint time and compute bounds in Version 3

For each replayed calendar, the program counts candidate slots and selected actions separately for each rate increment i, including the initial rate at i = 0. It verifies that the number of selected actions earning the increment is the smaller of C − D and T − D − Q_i − d z_i. The value z_i counts adoptions before job i in open mode and all adoptions in locked mode. The existing open case with T = 17 and C = 14 explicitly checks 13 eligible slots and 10 affordable actions for the first increment on the winning route.

## Other checks retained from Version 2

The parameter grid, score function, route enumeration and decision rules are unchanged. The code prints T, C, q, f, d, wait mode, η and g for each illustrative project, where q encodes cumulative validation. The printed numerator comparisons use exact integers. Both tables have the same digests as Versions 1 and 2.

- For Figure 1 the program checks the four displayed schedules, including the B and One witnesses. It verifies the active bill, science actions, output, release time and post-release slots. The 192-unit example uses q = 2, f = 3 and an open delay of 6.
- The combined ceilings J ≤ 2 and D ≤ 53 yield 1,088 at 192. The ceilings J ≤ 3 and D ≤ 69 yield 1,550 at 232. The log prints one attaining plan for each. A ceiling does not require exhausting its allowance.
- The 109-unit case uses g = 1/9. The five optimized values under adoption limits 0 through 4 are 1,144, 1,235, 1,261, 1,288 and 1,316 in units of nine times output. The code checks each one in addition to the four intervals.
- The 192-unit example with six conflict intervals has q = 0, f = 0 and an open delay of 24. It is a different instance from Figure 1. The 65-, 109-, 231- and 232-unit examples are outside the main grid. The fixed-deadline check at T = 17 is also separate.

For the main grid only one calendar is replayed for each optimal R cut set. B and One values are computed across the applicable prefixes. The script makes no claim to enumerate all timings of all histories. The article gives a dynamic program for a general finite instance. The supplied implementation enumerates feasible cut sets for these small, fixed instances to check the reported numerical claims.

The archived run used Python 3.11.2 on a single CPU with bytecode caching disabled. There is no random sampling and no fitted input. The code does not require a school account.
