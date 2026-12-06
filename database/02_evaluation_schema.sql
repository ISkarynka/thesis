-- Dashboard tables for the Freddie Mac notebook's aggregate exports.
-- Apply after 01_schema.sql.
PRAGMA foreign_keys = ON;
BEGIN IMMEDIATE;

CREATE TABLE evaluation_panels (
    panel TEXT PRIMARY KEY NOT NULL
) STRICT;

CREATE TABLE model_metrics (
    feature_set_id INTEGER NOT NULL REFERENCES feature_sets (feature_set_id),
    model TEXT NOT NULL CHECK (model IN ('Logistic Regression', 'XGBoost')),
    roc_auc REAL NOT NULL CHECK (roc_auc BETWEEN 0.0 AND 1.0),
    brier REAL NOT NULL CHECK (brier BETWEEN 0.0 AND 1.0),
    n_test INTEGER NOT NULL CHECK (n_test > 0),
    PRIMARY KEY (feature_set_id, model)
) STRICT;

CREATE TABLE shap_importance (
    feature_set_id INTEGER NOT NULL REFERENCES feature_sets (feature_set_id),
    feature TEXT NOT NULL CHECK (length(trim(feature)) > 0),
    importance_pct REAL NOT NULL CHECK (importance_pct BETWEEN 0.0 AND 100.0),
    PRIMARY KEY (feature_set_id, feature)
) STRICT;

CREATE INDEX idx_shap_importance_rank
    ON shap_importance (feature_set_id, importance_pct DESC, feature);

CREATE TABLE xai_summary (
    feature_set_id INTEGER NOT NULL REFERENCES feature_sets (feature_set_id),
    panel TEXT NOT NULL REFERENCES evaluation_panels (panel),
    n_loans INTEGER NOT NULL CHECK (n_loans > 0),
    tree_shap_shift_pp REAL NOT NULL CHECK (tree_shap_shift_pp BETWEEN 0.0 AND 100.0),
    lime_shift_pp REAL NOT NULL CHECK (lime_shift_pp BETWEEN 0.0 AND 100.0),
    random_shift_pp REAL NOT NULL CHECK (random_shift_pp BETWEEN 0.0 AND 100.0),
    shap_minus_lime_pp REAL NOT NULL CHECK (shap_minus_lime_pp BETWEEN -100.0 AND 100.0),
    ci_lower_pp REAL NOT NULL CHECK (ci_lower_pp BETWEEN -100.0 AND 100.0),
    ci_upper_pp REAL NOT NULL CHECK (ci_upper_pp BETWEEN ci_lower_pp AND 100.0),
    tree_shap_repeat_pct REAL NOT NULL CHECK (tree_shap_repeat_pct BETWEEN 0.0 AND 100.0),
    lime_repeat_pct REAL NOT NULL CHECK (lime_repeat_pct BETWEEN 0.0 AND 100.0),
    tree_shap_dti_pct REAL NOT NULL CHECK (tree_shap_dti_pct BETWEEN 0.0 AND 100.0),
    lime_dti_pct REAL NOT NULL CHECK (lime_dti_pct BETWEEN 0.0 AND 100.0),
    between_method_overlap_pct REAL NOT NULL
        CHECK (between_method_overlap_pct BETWEEN 0.0 AND 100.0),
    lime_local_r2 REAL NOT NULL CHECK (lime_local_r2 BETWEEN -1.0e308 AND 1.0),
    refit_n_loans INTEGER NOT NULL CHECK (refit_n_loans > 0),
    refit_n_runs INTEGER NOT NULL CHECK (refit_n_runs > 1),
    tree_shap_refit_pct REAL NOT NULL CHECK (tree_shap_refit_pct BETWEEN 0.0 AND 100.0),
    lime_refit_pct REAL NOT NULL CHECK (lime_refit_pct BETWEEN 0.0 AND 100.0),
    PRIMARY KEY (feature_set_id, panel)
) STRICT;

CREATE TABLE deletion_curves (
    feature_set_id INTEGER NOT NULL,
    panel TEXT NOT NULL,
    method TEXT NOT NULL CHECK (method IN ('TreeSHAP', 'LIME', 'Random')),
    n_groups INTEGER NOT NULL CHECK (n_groups > 0),
    mean_shift_pp REAL NOT NULL CHECK (mean_shift_pp BETWEEN 0.0 AND 100.0),
    PRIMARY KEY (feature_set_id, panel, method, n_groups),
    FOREIGN KEY (feature_set_id, panel) REFERENCES xai_summary (feature_set_id, panel)
) STRICT;

PRAGMA user_version = 2;
COMMIT;
