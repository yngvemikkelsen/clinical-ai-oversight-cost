# Derivation

## 1. The deployment threshold

For an intervention producing benefit `d_ben > 0` in a response-defined subgroup
of prevalence `p` and harm `d_harm < 0` outside it, net technical effect under
universal deployment is `p*d_ben + (1-p)*d_harm`. With `M` the monetary value
exposed to the intervention and `K` the strategy cost, net monetary benefit is
`NB = net_effect * M - K`. Setting `NB_universal > NB_no_action` and solving:

```
p* = ( |d_harm| + K/M ) / ( d_ben + |d_harm| )
```

which reduces to the cost-free form only in the limit `K/M -> 0`.

## 2. Why fixed cost becomes negligible

```
M = alpha * a * p_event * N * V * D
```

`K` is fixed while `M` scales with annual usage volume `N`, so `K/M` falls as `N`
rises. Cost becomes irrelevant to the threshold by arithmetic — a result commonly
reported for low-cost software interventions.

## 3. Why per-case cost does not

Let `k` be the verification cost per use. Then `k*N` is the annual verification
cost, incurred over the same horizon and discounted on the same basis as the
benefit stream, so `K = K_fixed + k*N*D`. The verification term is:

```
k*N*D / M  =  k*N*D / (alpha * a * p_event * N * V * D)
           =  k / (alpha * a * p_event * V)
```

Both `N` and the common discount factor `D` cancel, leaving

```
p* = [ |d_harm| + K_fixed/M + k/(alpha * a * p_event * V) ] / ( d_ben + |d_harm| )
```

The verification term is **scale-invariant**. It does not attenuate with volume,
which is exactly the mechanism by which fixed cost is shown to be negligible.

The divisor also shows the term is inflated by `1/a` and `1/p_event`:
verification is paid on every output reviewed, while benefit accrues only on the
adopted fraction that changes a decision for a patient who would otherwise
experience the event.

### 3a. Different timing profiles

Cancellation of `D` assumes cost and benefit streams share a timing profile.
Where they do not, write `D_C` for the cost stream and `D_B` for the benefit
stream; the term becomes

```
k * D_C / (alpha * a * p_event * V * D_B)
```

and the two factors cancel only if `D_C = D_B`. For a verification cost incurred
per use throughout the horizon, alongside a benefit stream accruing on the same
per-use basis, `D_C = D_B` holds by construction.

## 4. The workload condition

Delegation displaces clinician work `e` when the model is correct and generates
rework `f` when it is not; `k` is verification cost per use and `a` the adoption
rate. With `q` the per-case correctness rate, delegation is favourable in
workload terms when

```
e*q - f*(1-q) > k/a
```

Solving for `q`:

```
q > ( f + k/a ) / ( e + f )
```

Two properties follow.

**Feasibility.** An attainable `q <= 1` exists iff `(f + k/a)/(e + f) < 1`, i.e.
iff `f + k/a < e + f`, i.e. iff

```
k/a < e
```

`f` cancels. Where verification costs more per adopted case than the work
delegation displaces, no correctness rate makes delegation workload-beneficial,
whatever the rework burden.

**Demandingness.** Given feasibility, `f` sets how close to unity `q` must be.
Verification cost determines whether a solution exists; rework determines how
demanding it is.

## 5. Identifiability

| Quantity | Retrospectively recoverable? |
| --- | --- |
| `f` (rework) | In principle — detected errors generate corrective work that leaves traces |
| `k` (verification) | In principle — time-and-motion methods |
| `e` (displaced work) | **No** — in the historical record the clinician did the work |

`e` is the term deployment cases assume at full value and the term that cannot
be checked.

## 6. Two equivalences quoted in the manuscript

**Matching the strategy cost.** The `k` whose numerator contribution equals that
of `K/M`:

```
k = (K/M) * alpha * a * p_event * V
```

Note there is **no factor of `S`** here: the comparison is between two terms in
the numerator, not between a target shift in `p*` and `k`.

**A target shift in p\*.** Since `delta_p* = (k / divisor) / S`,

```
k = delta_p* * S * divisor      where S = d_ben + |d_harm|
```

Both are computed in `src/oversight_cost.py`.
