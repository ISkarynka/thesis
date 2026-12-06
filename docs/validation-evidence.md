# Local validation evidence

Verified on 6 December 2026 with Python 3.12.16, SQLite 3.53.1, Streamlit 1.68.0 and Chromium 158.0.8127.0.

## Test results

| Check | Result |
| --- | --- |
| Clean pinned package installation and pip check | Passed |
| python -m unittest discover -s tests -v | 11 passed |
| SQLite integrity check | ok |
| SQLite foreign-key check | 0 violations |
| Top-ten SHAP rank query | Used the idx_shap_importance_rank covering index |
| Local deployment launcher and browser navigation | Passed |
| Scenario download | Demo_Report_DEMO-668.txt contained 4.65% PD, 35% DTI and two borrowers |

## Scenario response time

Time from clicking **Apply example changes** until Chromium showed **4.65%** after a reset to **20.89%**. The browser remained open on the local Streamlit server.

| Trial | Duration (ms) |
| ---: | ---: |
| 1 | 192.9 |
| 2 | 151.1 |
| 3 | 182.8 |
| 4 | 144.9 |
| 5 | 239.3 |
| 6 | 257.5 |
| 7 | 168.8 |
| 8 | 178.2 |
| 9 | 150.8 |
| 10 | 199.5 |

Median 180.5 ms. Range 144.9 to 257.5 ms. See [browser screenshots](../screenshots/README.md).
