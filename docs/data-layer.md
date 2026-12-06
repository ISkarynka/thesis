# CredSupervise data layer

CredSupervise reads an SQLite snapshot of the Freddie Mac 2023 notebook results. The initializer assembles the snapshot from the four aggregate CSV exports and reuses the dataset and feature-set definitions from the original application schema.

## Entity–relationship diagram

~~~mermaid
erDiagram
    direction TB
    DATASET_VERSIONS ||--o{ FEATURE_SETS : defines
    FEATURE_SETS ||--o{ MODEL_METRICS : has
    FEATURE_SETS ||--o{ SHAP_IMPORTANCE : has
    FEATURE_SETS ||--o{ XAI_SUMMARY : has
    EVALUATION_PANELS ||--o{ XAI_SUMMARY : groups
    XAI_SUMMARY ||--o{ DELETION_CURVES : contains

    DATASET_VERSIONS {
        INTEGER dataset_id PK
        TEXT name
        TEXT version
        TEXT target_definition
    }
    FEATURE_SETS {
        INTEGER feature_set_id PK
        INTEGER dataset_id FK
        TEXT name
        TEXT version
        TEXT features_json
    }
    MODEL_METRICS {
        INTEGER feature_set_id PK, FK
        TEXT model PK
        REAL roc_auc
        REAL brier
        INTEGER n_test
    }
    SHAP_IMPORTANCE {
        INTEGER feature_set_id PK, FK
        TEXT feature PK
        REAL importance_pct
    }
    EVALUATION_PANELS {
        TEXT panel PK
    }
    XAI_SUMMARY {
        INTEGER feature_set_id PK, FK
        TEXT panel PK, FK
        INTEGER n_loans
        REAL tree_shap_shift_pp
        REAL lime_shift_pp
        REAL tree_shap_repeat_pct
        REAL lime_repeat_pct
    }
    DELETION_CURVES {
        INTEGER feature_set_id PK, FK
        TEXT panel PK, FK
        TEXT method PK
        INTEGER n_groups PK
        REAL mean_shift_pp
    }
~~~

The diagram shows the tables used for the dashboard. The original schema also defines users, applications, model versions, predictions, explanations, experiment runs and audit events for later application workflows. Dashboard data comes from aggregate exports, so those tables are empty in the distributed snapshot.

## Attributes, keys and constraints

| Table | Row grain and key | Stored results |
| --- | --- | --- |
| dataset_versions | One dataset and version, identified by dataset_id | Dataset provenance and target definition |
| feature_sets | One feature set within a dataset and version, identified by feature_set_id | Feature names and display label |
| model_metrics | One model per feature set | ROC-AUC, Brier score and held-out sample count |
| shap_importance | One feature per feature set | Share of total mean absolute TreeSHAP attribution |
| evaluation_panels | One named test-loan panel | Panel ID referenced by XAI summaries |
| xai_summary | One feature set and test-loan panel | Replacement shifts, confidence interval, repeatability, input and refit stability |
| deletion_curves | One feature set, panel, explanation ranking and number of replaced groups | Mean absolute change in predicted probability, in percentage points |

The SQL files define the complete attribute types. STRICT tables reject incompatible values. CHECK constraints limit score fractions to 0–1, overlap percentages to 0–100 and sample counts to positive values. Foreign keys link each evaluation record to its feature set and each deletion point to an existing summary. Primary and unique keys prevent duplicate rows.

## Indexes and database access

- The composite primary keys on result tables support filtering by feature set and panel. The dataset and feature-set unique keys support the initial version lookup.
- idx_shap_importance_rank serves the query for the ten highest-importance features in a feature set.
- The application opens the SQLite file in read-only mode and passes selected feature IDs as SQL parameters.

## Files and validation

- [01_schema.sql](../database/01_schema.sql) contains the original data layer.
- [02_evaluation_schema.sql](../database/02_evaluation_schema.sql) adds evaluation tables and the ranking index.
- [init_db.py](../database/init_db.py) creates and populates a validated snapshot.
- [credsupervise.sqlite3](../database/credsupervise.sqlite3) is the implemented database and contains 6 model metric rows, 63 feature-importance rows, 6 explanation summaries and 180 curve points.

Run python -m database.init_db to reproduce the snapshot. The initializer checks for complete model and panel results, verifies SQLite integrity and checks foreign keys before installing the database.
