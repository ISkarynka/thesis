# FinTech Lab II submission checklist

This checklist follows the final demonstration brief for the local CredSupervise application.

| Assignment | Submission evidence |
| --- | --- |
| System architecture | [Architecture diagram and component responsibilities](architecture.md) |
| Data layer | [ER diagram and design](data-layer.md), [SQL schema](../database/01_schema.sql), [evaluation tables](../database/02_evaluation_schema.sql), [implemented SQLite database](../database/credsupervise.sqlite3) and [initializer](../database/init_db.py) |
| UI and interaction design | [Five wireframes](ui-wireframes.pdf), [user flow](user-flow.md) and [local interface spec](interfaces.md) |
| Working MVP Version 1 | [First SQLite dashboard revision](https://github.com/ISkarynka/thesis/tree/2795c0f2f4ffa310d1d776a06a423269a88b6d62), including one complete export workflow |
| Functional application Version 2 | [Streamlit dashboard](../source/dashboard.py), [validated scenario logic](../source/scenario.py), [database queries](../database/results.py) and [screenshots](../screenshots/README.md) |
| Testing, security and performance | [Automated tests](../tests), [evaluation report](testing-security-performance.pdf) and [validation evidence](validation-evidence.md) |
| Deployment | [Installation and usage](../README.md), [pinned dependencies](../requirements.txt) and [local launch and database setup](../deployment/README.md) |
| Final repository | This branch's application, data layer, tests, documents, deployment and screenshots, with [final_report.pdf](../final_report.pdf) at the root |
| Final demonstration | English presentation and a runnable local demo of the same application version |

## Shared deployment and research extensions

Authentication, role-based access, live model inference, experiment history and validation on later loan vintages remain future work.
