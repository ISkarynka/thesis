from pathlib import Path

DATABASE_PATH = Path(__file__).with_name("credsupervise.sqlite3")
DATASET_NAME = "Freddie Mac Single-Family Loan-Level Dataset"
DATASET_VERSION = "2023 sample"
FEATURE_SET_VERSION = "1"
FEATURE_SETS = {
    "full": "Full feature set",
    "without_fico": "Without Classic FICO",
    "without_fico_and_selected_proxies": "Without Classic FICO and selected proxies",
}
EVALUATION_PANELS = {
    "Random": "Random test loans",
    "Near 90th percentile": "Near the full model's 90th percentile of predicted risk",
}
