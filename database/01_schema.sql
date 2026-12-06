-- Credit Risk Explanation and Evaluation Platform
-- Schema version 1. Run against a NEW database.
-- Every application connection must enable foreign_keys separately.
PRAGMA foreign_keys = ON;
BEGIN IMMEDIATE;

CREATE TABLE users (
    user_id INTEGER PRIMARY KEY,
    email TEXT NOT NULL COLLATE NOCASE UNIQUE CHECK (length(trim(email)) > 0),
    display_name TEXT NOT NULL CHECK (length(trim(display_name)) > 0),
    password_hash TEXT NOT NULL CHECK (length(password_hash) >= 32),
    role TEXT NOT NULL CHECK (role IN ('borrower', 'auditor')),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
) STRICT;

CREATE TABLE dataset_versions (
    dataset_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL CHECK (length(trim(name)) > 0),
    version TEXT NOT NULL CHECK (length(trim(version)) > 0),
    source_reference TEXT NOT NULL,
    target_definition TEXT NOT NULL CHECK (length(trim(target_definition)) > 0),
    positive_label TEXT NOT NULL CHECK (length(trim(positive_label)) > 0),
    snapshot_path TEXT NOT NULL,
    snapshot_sha256 TEXT CHECK (snapshot_sha256 IS NULL OR
        (length(snapshot_sha256) = 64 AND snapshot_sha256 NOT GLOB '*[^0-9a-f]*')),
    schema_json TEXT NOT NULL CHECK (
        CASE WHEN json_valid(schema_json) THEN json_type(schema_json) = 'object' ELSE 0 END),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    UNIQUE (name, version)
) STRICT;

CREATE TABLE feature_sets (
    feature_set_id INTEGER PRIMARY KEY,
    dataset_id INTEGER NOT NULL,
    name TEXT NOT NULL CHECK (length(trim(name)) > 0),
    version TEXT NOT NULL CHECK (length(trim(version)) > 0),
    description TEXT NOT NULL,
    features_json TEXT NOT NULL CHECK (
        CASE WHEN json_valid(features_json) THEN
            json_type(features_json) = 'array' AND json_array_length(features_json) > 0
        ELSE 0 END),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (dataset_id) REFERENCES dataset_versions (dataset_id) ON DELETE RESTRICT,
    UNIQUE (dataset_id, name, version),
    UNIQUE (feature_set_id, dataset_id)
) STRICT;

CREATE TABLE model_versions (
    model_id INTEGER PRIMARY KEY,
    dataset_id INTEGER NOT NULL,
    feature_set_id INTEGER NOT NULL,
    algorithm TEXT NOT NULL CHECK (algorithm IN ('logistic_regression', 'xgboost')),
    version TEXT NOT NULL CHECK (length(trim(version)) > 0),
    artifact_path TEXT NOT NULL CHECK (length(trim(artifact_path)) > 0),
    artifact_sha256 TEXT CHECK (artifact_sha256 IS NULL OR
        (length(artifact_sha256) = 64 AND artifact_sha256 NOT GLOB '*[^0-9a-f]*')),
    parameters_json TEXT NOT NULL DEFAULT '{}' CHECK (
        CASE WHEN json_valid(parameters_json) THEN json_type(parameters_json) = 'object' ELSE 0 END),
    decision_threshold REAL NOT NULL DEFAULT 0.5 CHECK (decision_threshold BETWEEN 0.0 AND 1.0),
    status TEXT NOT NULL DEFAULT 'registered' CHECK (status IN ('registered', 'approved', 'retired')),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (feature_set_id, dataset_id)
        REFERENCES feature_sets (feature_set_id, dataset_id) ON DELETE RESTRICT,
    UNIQUE (feature_set_id, algorithm, version),
    UNIQUE (model_id, dataset_id),
    CHECK (status <> 'approved' OR artifact_sha256 IS NOT NULL)
) STRICT;

CREATE TABLE applications (
    application_id INTEGER PRIMARY KEY,
    owner_id INTEGER NOT NULL,
    dataset_id INTEGER NOT NULL,
    source_record_id TEXT,
    feature_values_json TEXT NOT NULL CHECK (
        CASE WHEN json_valid(feature_values_json) THEN json_type(feature_values_json) = 'object' ELSE 0 END),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (owner_id) REFERENCES users (user_id) ON DELETE RESTRICT,
    FOREIGN KEY (dataset_id) REFERENCES dataset_versions (dataset_id) ON DELETE RESTRICT,
    UNIQUE (application_id, dataset_id)
) STRICT;

CREATE TABLE predictions (
    prediction_id INTEGER PRIMARY KEY,
    application_id INTEGER NOT NULL,
    model_id INTEGER NOT NULL,
    dataset_id INTEGER NOT NULL,
    risk_probability REAL NOT NULL CHECK (risk_probability BETWEEN 0.0 AND 1.0),
    decision_threshold REAL NOT NULL CHECK (decision_threshold BETWEEN 0.0 AND 1.0),
    predicted_class INTEGER NOT NULL CHECK (predicted_class IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (application_id, dataset_id)
        REFERENCES applications (application_id, dataset_id) ON DELETE RESTRICT,
    FOREIGN KEY (model_id, dataset_id)
        REFERENCES model_versions (model_id, dataset_id) ON DELETE RESTRICT,
    CHECK (predicted_class = CASE WHEN risk_probability >= decision_threshold THEN 1 ELSE 0 END)
) STRICT;

CREATE TABLE explanations (
    explanation_id INTEGER PRIMARY KEY,
    prediction_id INTEGER NOT NULL,
    method TEXT NOT NULL CHECK (method IN ('SHAP', 'LIME')),
    method_version TEXT NOT NULL CHECK (length(trim(method_version)) > 0),
    output_space TEXT NOT NULL CHECK (output_space IN ('probability', 'log_odds')),
    base_value REAL,
    attributions_json TEXT NOT NULL CHECK (
        CASE WHEN json_valid(attributions_json) THEN json_type(attributions_json) = 'object' ELSE 0 END),
    settings_json TEXT NOT NULL DEFAULT '{}' CHECK (
        CASE WHEN json_valid(settings_json) THEN json_type(settings_json) = 'object' ELSE 0 END),
    random_seed INTEGER CHECK (random_seed IS NULL OR random_seed >= 0),
    runtime_ms REAL NOT NULL CHECK (runtime_ms >= 0.0),
    summary_text TEXT,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (prediction_id) REFERENCES predictions (prediction_id) ON DELETE RESTRICT
) STRICT;

CREATE TABLE experiment_runs (
    experiment_id INTEGER PRIMARY KEY,
    model_id INTEGER NOT NULL,
    created_by INTEGER NOT NULL,
    name TEXT NOT NULL CHECK (length(trim(name)) > 0),
    method TEXT NOT NULL CHECK (method IN ('SHAP', 'LIME')),
    run_status TEXT NOT NULL CHECK (run_status IN ('completed', 'failed')),
    sample_count INTEGER NOT NULL CHECK (sample_count >= 0),
    settings_json TEXT NOT NULL CHECK (
        CASE WHEN json_valid(settings_json) THEN json_type(settings_json) = 'object' ELSE 0 END),
    metrics_json TEXT NOT NULL DEFAULT '{}' CHECK (
        CASE WHEN json_valid(metrics_json) THEN json_type(metrics_json) = 'object' ELSE 0 END),
    results_path TEXT,
    error_message TEXT,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (model_id) REFERENCES model_versions (model_id) ON DELETE RESTRICT,
    FOREIGN KEY (created_by) REFERENCES users (user_id) ON DELETE RESTRICT,
    CHECK ((run_status = 'completed' AND error_message IS NULL) OR
           (run_status = 'failed' AND length(trim(error_message)) > 0 AND error_message IS NOT NULL))
) STRICT;

CREATE TABLE audit_events (
    event_id INTEGER PRIMARY KEY,
    actor_id INTEGER,
    application_id INTEGER,
    event_type TEXT NOT NULL CHECK (length(trim(event_type)) > 0),
    details_json TEXT NOT NULL DEFAULT '{}' CHECK (
        CASE WHEN json_valid(details_json) THEN json_type(details_json) = 'object' ELSE 0 END),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (actor_id) REFERENCES users (user_id) ON DELETE RESTRICT,
    FOREIGN KEY (application_id) REFERENCES applications (application_id) ON DELETE RESTRICT
) STRICT;

-- UNIQUE constraints already create indexes for email and versioned identities.
CREATE INDEX idx_models_status_dataset ON model_versions (status, dataset_id);
CREATE INDEX idx_applications_owner_created ON applications (owner_id, created_at DESC);
CREATE INDEX idx_applications_dataset ON applications (dataset_id);
CREATE INDEX idx_predictions_application_created ON predictions (application_id, created_at DESC);
CREATE INDEX idx_predictions_model_created ON predictions (model_id, created_at DESC);
CREATE INDEX idx_explanations_prediction_method ON explanations (prediction_id, method, created_at DESC);
CREATE INDEX idx_experiments_model_method ON experiment_runs (model_id, method, created_at DESC);
CREATE INDEX idx_experiments_creator ON experiment_runs (created_by);
CREATE INDEX idx_audit_application_created ON audit_events (application_id, created_at DESC);
CREATE INDEX idx_audit_actor_created ON audit_events (actor_id, created_at DESC);

-- Versioned research definitions and application inputs are snapshots.
CREATE TRIGGER dataset_versions_no_update BEFORE UPDATE ON dataset_versions
BEGIN SELECT RAISE(ABORT, 'Create a new dataset version instead of changing a snapshot'); END;
CREATE TRIGGER feature_sets_no_update BEFORE UPDATE ON feature_sets
BEGIN SELECT RAISE(ABORT, 'Create a new feature set version instead of changing its definition'); END;
CREATE TRIGGER model_versions_content_no_update
BEFORE UPDATE OF model_id, dataset_id, feature_set_id, algorithm, version, artifact_path,
    artifact_sha256, parameters_json, decision_threshold, created_at ON model_versions
BEGIN SELECT RAISE(ABORT, 'Create a new model version instead of changing model content'); END;
CREATE TRIGGER applications_no_update BEFORE UPDATE ON applications
BEGIN SELECT RAISE(ABORT, 'Application inputs are snapshots; create a new application'); END;

CREATE TRIGGER predictions_no_update BEFORE UPDATE ON predictions
BEGIN SELECT RAISE(ABORT, 'Predictions are append-only'); END;
CREATE TRIGGER predictions_no_delete BEFORE DELETE ON predictions
BEGIN SELECT RAISE(ABORT, 'Predictions are append-only'); END;
CREATE TRIGGER explanations_no_update BEFORE UPDATE ON explanations
BEGIN SELECT RAISE(ABORT, 'Explanations are append-only'); END;
CREATE TRIGGER explanations_no_delete BEFORE DELETE ON explanations
BEGIN SELECT RAISE(ABORT, 'Explanations are append-only'); END;
CREATE TRIGGER experiment_runs_no_update BEFORE UPDATE ON experiment_runs
BEGIN SELECT RAISE(ABORT, 'Finished experiment runs are snapshots'); END;
CREATE TRIGGER experiment_runs_no_delete BEFORE DELETE ON experiment_runs
BEGIN SELECT RAISE(ABORT, 'Finished experiment runs are snapshots'); END;
CREATE TRIGGER audit_events_no_update BEFORE UPDATE ON audit_events
BEGIN SELECT RAISE(ABORT, 'Audit events are append-only'); END;
CREATE TRIGGER audit_events_no_delete BEFORE DELETE ON audit_events
BEGIN SELECT RAISE(ABORT, 'Audit events are append-only'); END;

PRAGMA user_version = 1;
COMMIT;
