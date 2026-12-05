CREATE TABLE IF NOT EXISTS assets (
    asset_id TEXT PRIMARY KEY,
    asset_name TEXT NOT NULL,
    asset_type TEXT NOT NULL,
    description TEXT,
    lifecycle_status TEXT NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS components (
    component_id TEXT PRIMARY KEY,
    asset_id TEXT NOT NULL REFERENCES assets(asset_id) ON DELETE CASCADE,
    component_name TEXT NOT NULL,
    component_type TEXT NOT NULL,
    lifecycle_status TEXT NOT NULL DEFAULT 'active',
    installed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS sensor_readings (
    reading_id BIGSERIAL PRIMARY KEY,
    component_id TEXT NOT NULL REFERENCES components(component_id) ON DELETE CASCADE,
    sensor_type TEXT NOT NULL,
    measured_value DOUBLE PRECISION NOT NULL,
    unit TEXT NOT NULL,
    quality_flag TEXT NOT NULL DEFAULT 'valid',
    recorded_at TIMESTAMPTZ NOT NULL,
    source_label TEXT NOT NULL DEFAULT 'synthetic'
);
CREATE INDEX IF NOT EXISTS idx_sensor_readings_component_time
    ON sensor_readings(component_id, recorded_at DESC);

CREATE TABLE IF NOT EXISTS test_runs (
    test_id TEXT PRIMARY KEY,
    component_id TEXT NOT NULL REFERENCES components(component_id) ON DELETE CASCADE,
    test_type TEXT NOT NULL,
    test_status TEXT NOT NULL,
    summary TEXT,
    executed_at TIMESTAMPTZ NOT NULL,
    source_label TEXT NOT NULL DEFAULT 'synthetic'
);

CREATE TABLE IF NOT EXISTS maintenance_records (
    maintenance_id TEXT PRIMARY KEY,
    component_id TEXT NOT NULL REFERENCES components(component_id) ON DELETE CASCADE,
    maintenance_type TEXT NOT NULL,
    maintenance_status TEXT NOT NULL,
    notes TEXT,
    performed_at TIMESTAMPTZ NOT NULL,
    source_label TEXT NOT NULL DEFAULT 'synthetic'
);

CREATE TABLE IF NOT EXISTS anomaly_results (
    anomaly_id BIGSERIAL PRIMARY KEY,
    component_id TEXT NOT NULL REFERENCES components(component_id),
    sensor_type TEXT NOT NULL,
    measured_value DOUBLE PRECISION NOT NULL,
    anomaly_score DOUBLE PRECISION NOT NULL,
    is_anomaly BOOLEAN NOT NULL,
    detected_at TIMESTAMPTZ NOT NULL,
    model_name TEXT NOT NULL DEFAULT 'IsolationForest',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_anomaly_results_component_time
    ON anomaly_results(component_id, detected_at DESC);
CREATE UNIQUE INDEX IF NOT EXISTS idx_anomaly_results_unique_reading
    ON anomaly_results(component_id, sensor_type, detected_at);
CREATE TABLE IF NOT EXISTS alarm_status (
    alarm_id BIGSERIAL PRIMARY KEY,
    anomaly_id BIGINT NOT NULL UNIQUE
        REFERENCES anomaly_results(anomaly_id),
    status TEXT NOT NULL DEFAULT 'New',
    acknowledged_at TIMESTAMPTZ,
    resolved_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);