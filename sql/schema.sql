-- ============================================
-- Data Leak Detection System - Database Schema
-- ============================================

-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(150) NOT NULL UNIQUE,
    role VARCHAR(50) DEFAULT 'viewer',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Data sources being monitored
CREATE TABLE data_sources (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    type VARCHAR(50) NOT NULL,  -- e.g., 'database', 's3', 'api'
    location VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Access logs from all data sources
CREATE TABLE access_logs (
    id SERIAL PRIMARY KEY,
    source_id INT REFERENCES data_sources(id),
    user_id INT REFERENCES users(id),
    action VARCHAR(100),           -- e.g., 'READ', 'DOWNLOAD', 'EXPORT'
    records_accessed INT DEFAULT 0,
    ip_address VARCHAR(50),
    accessed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Detected leak alerts
CREATE TABLE leak_alerts (
    id SERIAL PRIMARY KEY,
    source_id INT REFERENCES data_sources(id),
    user_id INT REFERENCES users(id),
    severity VARCHAR(20) CHECK (severity IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    alert_type VARCHAR(100),       -- e.g., 'BULK_DOWNLOAD', 'UNUSUAL_ACCESS', 'OFF_HOURS'
    description TEXT,
    is_resolved BOOLEAN DEFAULT FALSE,
    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP
);

-- Anomaly patterns for detection rules
CREATE TABLE detection_rules (
    id SERIAL PRIMARY KEY,
    rule_name VARCHAR(150) NOT NULL,
    threshold INT,
    time_window_minutes INT,
    severity VARCHAR(20),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Audit trail for all alert actions
CREATE TABLE audit_trail (
    id SERIAL PRIMARY KEY,
    alert_id INT REFERENCES leak_alerts(id),
    action_taken VARCHAR(200),
    taken_by INT REFERENCES users(id),
    notes TEXT,
    action_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_access_logs_user ON access_logs(user_id);
CREATE INDEX idx_access_logs_source ON access_logs(source_id);
CREATE INDEX idx_access_logs_time ON access_logs(accessed_at);
CREATE INDEX idx_leak_alerts_severity ON leak_alerts(severity);
CREATE INDEX idx_leak_alerts_resolved ON leak_alerts(is_resolved);
