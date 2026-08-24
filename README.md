# clinical-ai-oversight-cost

Reproduction materials for:

> Mikkelsen Y. **Pricing the cognitive space that meaningful oversight of clinical AI requires.**
> *[journal]* [year]. doi:[to be added on acceptance]

Meaningful oversight of clinical artificial intelligence requires cognitive space.
Creating cognitive space consumes clinician time and attention — a recurrent,
per-case resource. This repository contains the derivation and the arithmetic
showing that a per-case verification cost, unlike a fixed strategy cost, does not
attenuate as deployment volume rises, instantiated on a published
deployment-threshold model.

## Contents

| Path | Description |
| --- | --- |
| `src/oversight_cost.py` | Single self-contained script; reproduces Table 1 and the equivalence figures quoted in the text |
| `outputs/table1.csv` | Table 1 of the manuscript |
| `outputs/equivalences.csv` | Verification budgets corresponding to stated threshold effects |
| `docs/derivation.md` | Full derivation, including the two-discount-factor case |
| `CITATION.cff` | Citation metadata |
| `.zenodo.json` | Zenodo deposit metadata |

## Running

The script carries [PEP 723](https://peps.python.org/pep-0723/) inline metadata
and needs no environment setup beyond [`uv`](https://docs.astral.sh/uv/):

```bash
uv run src/oversight_cost.py
```

Or with a local interpreter (Python >= 3.11, pandas):

```bash
python src/oversight_cost.py
```

Output is written to `outputs/` and printed to stdout.

## The result in one line

With the base-case parameters of the source model, verification would have to
consume under **0.10 seconds** of clinician attention per retrieval to contribute
as little to the deployment threshold as the entire modelled five-year strategy
cost does. Thirty seconds per retrieval costs approximately **€454 000** over five
years at a single health trust, against a modelled strategy cost of **€1 468**.

## Parameters and their status

All base-case parameters are taken from Multimedia Appendix 5 (Table S1) of the
source deployment-threshold model and are listed at the top of the script.

Three parameters entering the value exposed to the intervention — the mapping
from technical metric to decision accuracy, the adoption rate, and the event
probability conditional on an adopted erroneous output — are labelled
**ILLUSTRATIVE** in that appendix, with no published source. Results here are
therefore statements about the **relative magnitude of two terms within one
model's scenario**, not absolute euro estimates. Reusing these numbers outside
that scenario is not supported.

Clinician opportunity cost (2025 NOK): NOK 109 950 monthly earnings for
specialist medical practitioners (SSB StatBank table 11418), uplifted 30% for
employer contributions and social costs per DFØ guidance, over 1 650 productive
hours per full-time equivalent per year. NOK/EUR conversion at 11.30; state the
rate and date when quoting euro figures.

## Corrections

An earlier working version of this calculation contained two errors, both fixed
here and neither affecting the cost or five-year-total columns:

1. The verification term was written as `k*N/M`, which leaves the discount factor
   uncancelled and compares an annual cost against a five-year discounted
   denominator. The correct decomposition is `K = K_fixed + k*N*D`, giving a
   divisor of `alpha * adoption * p_event * V`.
2. Solving for the `k` whose contribution matches `K/M` incorrectly included a
   factor of `S = d_ben + |d_harm|`. That factor applies only when converting a
   target *shift* in `p*` into `k`.

## Licence

Code: MIT (see `LICENSE`). Documentation and derivation text: CC BY 4.0.
