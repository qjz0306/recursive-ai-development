# A project with a deadline and a compute cap

This is the numerical technology in sections 7–8 of *When Should AI Tools Build Their Successors? The Value of Recursive Development Under Time and Compute Limits*, working paper v3. Section references below refer to that version. The more general theorems allow other inputs. The executable examples implement only equation (9).

## The two decisions

1. **Release** a tool. A successful job raises the output of every subsequent science action, even if the team never changes developer.
2. **Adopt** a developer. Pay setup and wait immediately before its first development job. This can shorten later jobs. The resulting release is the same regardless of who built it.

All inputs are known. Jobs succeed sequentially. There is one active resource. Jobs and setup cannot overlap science, validation or adoption waits. Waiting and validation cost time alone. Science during validation uses the last released version. Development may stop after any prefix, including zero. Unfinished work and terminal tool quality receive no reward.

| Symbol | Python input | Meaning |
|---|---|---|
| C | C | Positive integer cap on active compute |
| T | T | Integer time slots, T ≥ C. Slack H = T − C |
| g | g | Positive science increment. Version i earns Aᵢ = 1 + gi |
| η | eta | Developer transfer from 0 to 1. Job i with developer m < i takes c(m,i) = ⌈i²/(1+ηm)⌉ active units |
| Qᵢ | q | Cumulative validation. Codes 0, 2, −5 give 0, 2i, 5i². Each job adds Qᵢ − Qᵢ₋₁ |
| f | f | Nonnegative integer active setup cost per adopted developer |
| d | d | Nonnegative integer wait per adoption |
| Mode | locked | True forbids science in adoption waits. False permits it |

The fee is separate from the wait. Science never needs adoption. The validation code −5 is a label for positive quadratic time.

## Score a canonical plan (Theorem 1)

Stop after n jobs. The cut set K contains the versions adopted as developers, each just after its release. For job i the developer pᵢ is the largest cut strictly below i, or zero. Define J = |K|, jᵢ = number of cuts below i, D = fJ + Σ c(pᵢ,i). The time of final release with earliest work is D + Qₙ + dJ. Both D ≤ C and D + Qₙ + dJ ≤ T must hold.

With [x]₊ = max(x,0), zᵢ = jᵢ in open mode or J in locked mode (including i = 0), ΔA₀ = 1 and ΔAᵢ = g for i > 0, the score is

    Y = Aₙ(C − D) − Σᵢ₌₀…ₙ ΔAᵢ [Qᵢ + d zᵢ − H]₊.

Place mandatory steps as early as possible. Fill the latest eligible slots with up to C − D science actions. This yields S = C − D in open mode and S = C − D − [dJ − H]₊ in locked mode. If Z sums the release indices used for science, Y = S + gZ. For g = a/b the solver compares bS + aZ as integers.

D/C is the displayed development share. Consumed share is D/(D+S). The share of time before the final release can differ from both. The timeline shows one calendar per canonical path. Other timings or equivalent histories can exist.

## Solve and recover ties (§§5–6)

A stops immediately. B permits no cuts. One permits at most one cut. R permits every cut set. All optimize their own endpoint. Hence A ≤ B ≤ One ≤ R in optimized output, even if a forced switch would hurt.

For each endpoint n the solver precomputes block work W(m,t) = Σᵢ₌ₘ₊₁…ₜ c(m,i) and cumulative penalties. Appending jobs m+1 through t with j cuts costs Aₙ times block work plus the setup fee weighted by Aₙ when j > 0. Open mode adds g times the sum of [Qᵢ + dj − H]₊ over these jobs. Denote the result by Lⱼ(m,t).

    U₀(t) = L₀(0,t)
    Uⱼ(t) = min over j ≤ m < t of Uⱼ₋₁(m) + Lⱼ(m,t)

In locked mode add the entire delay penalty once at (n,j), including the index-zero term. Subtract costs from C Aₙ. Lemma 2 permits formal intermediate scores because every infeasible winner would be strictly dominated by stopping earlier. Recovered winners are checked for feasibility. This reasoning depends on free stopping.

The bound n(n+1)/2 ≤ C follows from η ≤ 1. With depth N, the value computation uses O(N⁴) arithmetic operations. The solver preserves every minimizing predecessor, groups reachable bills by exact amount and counts paths through the resulting graph. Extra work is needed for tie recovery. Listing paths explicitly may require exponential time. The software exposes every winning (n,J,D) and K, without enumerating irrelevant time placements.

## Interpretation

The premium is R − B. Relative lift is (R − B)/B. The gain from one permitted adoption is One − B. The residual R − One values repeated adoption. Using A as the benchmark also includes the value of ordinary upgrades.

At fixed slack, the strict-gain test in Theorem 3 compares an endpoint's formal advantage with the output lost by forcing B away from its own optimum. Theorem 4 gives a conditional persistence result for the **absolute** premium when validation is zero, positive science increments are nonincreasing and savings for each developer are nondecreasing across later jobs. It covers increasing C at fixed H or increasing H at fixed C. A fixed deadline can reverse this conclusion. The default example has positive validation and is outside that theorem.

The optimization only values scientific output by the deadline. No calibration, sampling distribution or universal allocation is implied. The simulator sliders explore the same model between reference levels. Only the documented grid contributes to the aggregate counts.
