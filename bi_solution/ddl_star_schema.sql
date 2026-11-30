PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS dim_time (
    time_key INTEGER PRIMARY KEY,
    timestamp_utc TEXT NOT NULL,
    date_value TEXT NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    day INTEGER NOT NULL CHECK (day BETWEEN 1 AND 31)
);

CREATE TABLE IF NOT EXISTS dim_modality (
    modality_key INTEGER PRIMARY KEY,
    modality_name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_source (
    source_key INTEGER PRIMARY KEY,
    source_name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_entity (
    entity_key INTEGER PRIMARY KEY,
    entity_id TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS fact_multimodal_observation (
    observation_key INTEGER PRIMARY KEY,
    time_key INTEGER NOT NULL REFERENCES dim_time(time_key),
    modality_key INTEGER NOT NULL REFERENCES dim_modality(modality_key),
    source_key INTEGER NOT NULL REFERENCES dim_source(source_key),
    entity_key INTEGER NOT NULL REFERENCES dim_entity(entity_key),
    record_id TEXT NOT NULL UNIQUE,
    numeric_value REAL NOT NULL,
    quality_score REAL NOT NULL CHECK (quality_score BETWEEN 0 AND 1),
    quality_pass INTEGER NOT NULL CHECK (quality_pass IN (0, 1)),
    loaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_fact_observation_time
    ON fact_multimodal_observation(time_key);
CREATE INDEX IF NOT EXISTS idx_fact_observation_modality_time
    ON fact_multimodal_observation(modality_key, time_key);
CREATE INDEX IF NOT EXISTS idx_fact_observation_entity_time
    ON fact_multimodal_observation(entity_key, time_key);

CREATE VIEW IF NOT EXISTS M1 AS
SELECT
    t.date_value AS observation_date,
    m.modality_name AS modality,
    COUNT(*) AS observation_count,
    ROUND(AVG(f.quality_score), 4) AS avg_quality_score,
    ROUND(100.0 * SUM(f.quality_pass) / COUNT(*), 2) AS pass_rate_pct
FROM fact_multimodal_observation AS f
JOIN dim_time AS t ON t.time_key = f.time_key
JOIN dim_modality AS m ON m.modality_key = f.modality_key
GROUP BY t.date_value, m.modality_name;

CREATE VIEW IF NOT EXISTS M2 AS
SELECT
    m.modality_name AS modality,
    COUNT(*) AS observation_count,
    COUNT(DISTINCT f.entity_key) AS entity_count,
    ROUND(AVG(f.quality_score), 4) AS avg_quality_score,
    ROUND(100.0 * SUM(f.quality_pass) / COUNT(*), 2) AS pass_rate_pct
FROM fact_multimodal_observation AS f
JOIN dim_modality AS m ON m.modality_key = f.modality_key
GROUP BY m.modality_name;

CREATE VIEW IF NOT EXISTS M3 AS
SELECT
    s.source_name AS source,
    COUNT(*) AS observation_count,
    COUNT(DISTINCT f.modality_key) AS modality_count,
    COUNT(DISTINCT f.entity_key) AS entity_count,
    ROUND(AVG(f.quality_score), 4) AS avg_quality_score,
    ROUND(100.0 * SUM(f.quality_pass) / COUNT(*), 2) AS pass_rate_pct
FROM fact_multimodal_observation AS f
JOIN dim_source AS s ON s.source_key = f.source_key
GROUP BY s.source_name;
