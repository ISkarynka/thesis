"""Validated calculations for the illustrative mortgage scenarios."""

from dataclasses import dataclass

DEMO_CASES = {
    "DEMO-668": {
        "label": "Restructuring example",
        "state": "IL", "fico": 668, "dti": 46, "cltv": 95,
        "upb": 380000, "borrowers": 1, "base_pd": 20.89,
    },
    "DEMO-PRIME": {
        "label": "Low-risk example",
        "state": "FL", "fico": 794, "dti": 38, "cltv": 80,
        "upb": 104000, "borrowers": 1, "base_pd": 1.42,
    },
    "DEMO-BORDERLINE": {
        "label": "Near-threshold example",
        "state": "IL", "fico": 754, "dti": 47, "cltv": 97,
        "upb": 113000, "borrowers": 1, "base_pd": 5.79,
    },
    "DEMO-HIGH-RISK": {
        "label": "High-risk example",
        "state": "IL", "fico": 681, "dti": 49, "cltv": 94,
        "upb": 128000, "borrowers": 1, "base_pd": 18.40,
    },
}
DEMO_THRESHOLD = 5.85

DTI_RANGE = (15, 50)
CLTV_RANGE = (40, 100)
BORROWER_COUNTS = (1, 2)
PRESET = (35, 80, 2)


@dataclass(frozen=True)
class ScenarioResult:
    probability: float
    impacts: tuple[float, float, float]


def calculate_scenario(case_id, dti, cltv, borrowers):
    if case_id not in DEMO_CASES:
        raise ValueError("Choose an available example loan.")
    if not isinstance(dti, (int, float)) or not DTI_RANGE[0] <= dti <= DTI_RANGE[1]:
        raise ValueError("Debt-to-income must be between 15 and 50 percent.")
    if not isinstance(cltv, (int, float)) or not CLTV_RANGE[0] <= cltv <= CLTV_RANGE[1]:
        raise ValueError("Combined loan-to-value must be between 40 and 100 percent.")
    if borrowers not in BORROWER_COUNTS:
        raise ValueError("Choose one or two borrowers.")

    case = DEMO_CASES[case_id]
    baseline = case["base_pd"]
    after_dti = max(0.8, baseline - (case["dti"] - dti) * 0.6945)
    after_cltv = max(0.6, after_dti - (case["cltv"] - cltv) * 0.234)
    probability = after_cltv * (0.4774 if borrowers == 2 else 1.0)
    return ScenarioResult(
        probability, (after_dti - baseline, after_cltv - after_dti, probability - after_cltv)
    )
