-- ============================================
-- Seed Data for Testing
-- ============================================

INSERT INTO users (username, email, role) VALUES
('admin', 'admin@company.com', 'admin'),
('john_doe', 'john@company.com', 'analyst'),
('jane_smith', 'jane@company.com', 'viewer'),
('bob_dev', 'bob@company.com', 'developer');

INSERT INTO data_sources (name, type, location) VALUES
('Customer DB', 'database', 'prod-db.company.internal'),
('S3 Data Bucket', 's3', 's3://company-data-bucket'),
('Payment API', 'api', 'https://payments.company.internal'),
('HR Records DB', 'database', 'hr-db.company.internal');

INSERT INTO detection_rules (rule_name, threshold, time_window_minutes, severity) VALUES
('Bulk Download', 1000, 10, 'HIGH'),
('Off Hours Access', 1, 60, 'MEDIUM'),
('Multiple Source Access', 5, 30, 'CRITICAL'),
('Unusual IP Access', 3, 15, 'HIGH');

INSERT INTO access_logs (source_id, user_id, action, records_accessed, ip_address) VALUES
(1, 2, 'READ', 5000, '192.168.1.10'),
(1, 2, 'DOWNLOAD', 8000, '192.168.1.10'),
(2, 3, 'READ', 200, '10.0.0.5'),
(3, 4, 'EXPORT', 15000, '203.0.113.42'),
(4, 2, 'READ', 300, '192.168.1.10');

INSERT INTO leak_alerts (source_id, user_id, severity, alert_type, description) VALUES
(1, 2, 'HIGH', 'BULK_DOWNLOAD', 'User downloaded over 8000 records in 10 minutes'),
(3, 4, 'CRITICAL', 'UNUSUAL_ACCESS', 'Export of 15000 payment records from unknown IP'),
(4, 2, 'MEDIUM', 'OFF_HOURS', 'HR records accessed outside business hours');
