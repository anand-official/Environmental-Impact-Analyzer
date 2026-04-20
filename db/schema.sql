CREATE TABLE IF NOT EXISTS environment_data (
    id SERIAL PRIMARY KEY,
    city VARCHAR(255) NOT NULL,
    pollutant VARCHAR(50) NOT NULL,
    value DOUBLE PRECISION NOT NULL,
    "timestamp" TIMESTAMPTZ NOT NULL,
    CONSTRAINT uq_environment_data UNIQUE (city, pollutant, "timestamp")
);

CREATE INDEX IF NOT EXISTS idx_environment_data_city ON environment_data (city);
CREATE INDEX IF NOT EXISTS idx_environment_data_pollutant ON environment_data (pollutant);
CREATE INDEX IF NOT EXISTS idx_environment_data_timestamp ON environment_data ("timestamp");

CREATE TABLE IF NOT EXISTS impact_scores (
    id SERIAL PRIMARY KEY,
    city VARCHAR(255) NOT NULL,
    score DOUBLE PRECISION NOT NULL,
    risk_level VARCHAR(50) NOT NULL,
    calculated_at TIMESTAMPTZ NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_impact_scores_city ON impact_scores (city);
CREATE INDEX IF NOT EXISTS idx_impact_scores_risk ON impact_scores (risk_level);
CREATE INDEX IF NOT EXISTS idx_impact_scores_calculated_at ON impact_scores (calculated_at);

