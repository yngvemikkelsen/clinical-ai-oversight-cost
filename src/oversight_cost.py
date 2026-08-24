# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas"]
# ///
"""
Verification cost in clinical AI deployment: reproduces Table 1 of

    Mikkelsen Y. Pricing the cognitive space that meaningful oversight of
    clinical AI requires. [journal] [year].

DERIVATION
----------
For a sign-changing intervention with benefit d_ben > 0 in a response-defined
subgroup of prevalence p and harm d_harm < 0 outside it, the universal
deployment threshold against no action is

    p* = ( |d_harm| + K/M ) / ( d_ben + |d_harm| )

with M = alpha * a * p_event * N * V * D the value exposed to the intervention.

Clinician verification is a PER-CASE cost. Let k be the verification cost per
use, so k*N is the annual verification cost, incurred over the same horizon and
discounted on the same basis as the benefit stream. Then K = K_fixed + k*N*D and

    k*N*D / M  =  k / (alpha * a * p_event * V)

Both N and the common discount factor D cancel. The verification term is
therefore scale-invariant: unlike K_fixed/M it does not attenuate as deployment
volume rises. This assumes cost and benefit streams share a timing profile;
where they do not, the two discount factors do not cancel and must be carried
explicitly.

    p* = [ |d_harm| + K_fixed/M + k/(alpha*a*p_event*V) ] / ( d_ben + |d_harm| )

NOTE ON A CORRECTED EARLIER VERSION
-----------------------------------
An earlier draft of this script used a divisor of M/N (= alpha*a*p_event*V*D)
and additionally multiplied by S when solving for the k that matches K/M. Both
were errors. The divisor is alpha*a*p_event*V; and matching the K/M term in the
NUMERATOR requires k = (K/M) * divisor, with no factor of S. The factor of S
applies only when converting a target SHIFT in p* into k.

INPUTS
------
All base-case parameters are taken from the source deployment-threshold model's
Multimedia Appendix 5 (Table S1). Three parameters entering M (alpha, adoption,
p_event) are labelled ILLUSTRATIVE in that appendix with no published source;
results below are therefore statements about the RELATIVE magnitude of two terms
within one model's scenario, not absolute euro estimates.

Clinician opportunity cost (2025 NOK):
    109 950 NOK/month  SSB StatBank table 11418, specialist medical
                       practitioners (STYRK 2212)
    x 1.30             DFOe standard uplift for employer contributions and
                       social costs
    / 1 650 h/FTE/year  productive-hours assumption
"""

from __future__ import annotations
from pathlib import Path
import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "outputs"

# ------------------------------------------------------------------ inputs
# Source model base case (Appendix 5, Table S1) -- VERIFY BEFORE REUSE
ALPHA = 0.70          # technical metric -> decision accuracy   [ILLUSTRATIVE]
ADOPTION = 0.60       # retrieval output adopted into decision  [ILLUSTRATIVE]
P_EVENT = 0.12        # adverse event | adopted erroneous output [ILLUSTRATIVE]
N = 133_000.0         # annual retrievals
V = 11_458.0          # EUR, monetary value of one averted event
K_IMPL = 800.0        # EUR, one-off implementation cost
K_ANNUAL = 150.0      # EUR, annual maintenance
D_BEN = 0.075745      # mean dMRR@10, benefited group
D_HARM = -0.076593    # mean dMRR@10, harmed group
DISCOUNT, HORIZON = 0.04, 5

# Clinician opportunity cost
NOK_MONTH, MONTHS, UPLIFT, PROD_HOURS = 109_950, 12, 1.30, 1_650
FX = 11.30            # NOK per EUR -- state rate and date in the manuscript

# ----------------------------------------------------------------- derived
S = D_BEN + abs(D_HARM)
D_FACTOR = sum(1 / (1 + DISCOUNT) ** t for t in range(1, HORIZON + 1))
K = K_IMPL + K_ANNUAL * D_FACTOR
M = ALPHA * ADOPTION * P_EVENT * N * V * D_FACTOR
K_RATIO = K / M
DIVISOR = ALPHA * ADOPTION * P_EVENT * V     # divisor of the verification term
P_STAR_0 = abs(D_HARM) / S                   # cost-free threshold
P_STAR = (abs(D_HARM) + K_RATIO) / S         # exact threshold
RATE_NOK = NOK_MONTH * MONTHS * UPLIFT / PROD_HOURS
RATE_EUR = RATE_NOK / FX


def k_for_shift(shift: float) -> float:
    """Per-retrieval verification cost that shifts p* by `shift`."""
    return shift * S * DIVISOR


def k_matching_strategy_cost() -> float:
    """k whose contribution to the numerator equals that of K/M."""
    return K_RATIO * DIVISOR


def shift_from_k(k: float) -> float:
    return k / DIVISOR / S


def five_year_cost(k: float) -> float:
    return k * N * D_FACTOR


def seconds(k: float) -> float:
    return k / RATE_EUR * 3600


def table1() -> pd.DataFrame:
    rows = []
    for secs in (15, 30, 60, 120):
        k = RATE_EUR * secs / 3600
        rows.append({
            "verification_per_retrieval_s": secs,
            "cost_eur": round(k, 2),
            "five_year_total_eur": round(five_year_cost(k), -3),
            "multiple_of_K": round(five_year_cost(k) / K),
            "shift_in_p_star": round(shift_from_k(k), 3),
        })
    return pd.DataFrame(rows)


def equivalences() -> pd.DataFrame:
    rows = []
    for label, k in [
        ("contributes as much as K does", k_matching_strategy_cost()),
        ("shifts p* by 0.001", k_for_shift(0.001)),
        ("shifts p* by 0.01", k_for_shift(0.01)),
    ]:
        rows.append({
            "requirement": label,
            "k_eur_per_retrieval": round(k, 5),
            "seconds_of_clinician_time": round(seconds(k), 3),
            "clinician_hours_per_year": round(seconds(k) * N / 3600, 2),
        })
    return pd.DataFrame(rows)


def main() -> None:
    print("=== derived quantities ===")
    for lbl, val in [
        ("S = d_ben + |d_harm|", f"{S:.6f}"),
        ("5-year discount factor", f"{D_FACTOR:.4f}"),
        ("K (strategy cost, EUR)", f"{K:,.2f}"),
        ("M (EUR)", f"{M:,.0f}"),
        ("K/M", f"{K_RATIO:.3e}"),
        ("divisor alpha*a*p_event*V (EUR)", f"{DIVISOR:,.2f}"),
        ("M/N (value exposed per retrieval, EUR)", f"{M/N:,.2f}"),
        ("p* cost-free / exact", f"{P_STAR_0:.6f} / {P_STAR:.6f}"),
        ("clinician rate", f"NOK {RATE_NOK:,.2f}/h = EUR {RATE_EUR:,.2f}/h"),
    ]:
        print(f"  {lbl:<40s} {val}")

    t1, eq = table1(), equivalences()
    print("\n=== Table 1 ===")
    print(t1.to_string(index=False))
    print("\n=== equivalences ===")
    print(eq.to_string(index=False))

    OUT.mkdir(exist_ok=True)
    t1.to_csv(OUT / "table1.csv", index=False)
    eq.to_csv(OUT / "equivalences.csv", index=False)
    print(f"\nwrote {OUT}/table1.csv and {OUT}/equivalences.csv")


if __name__ == "__main__":
    main()
