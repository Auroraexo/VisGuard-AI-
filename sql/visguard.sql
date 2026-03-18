CREATE DATABASE IF NOT EXISTS visguard DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE visguard;

CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS detection_records (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    stored_filename VARCHAR(255) NOT NULL,
    file_size_mb DECIMAL(10,2) DEFAULT 0,
    duration_sec DECIMAL(10,2) DEFAULT 0,
    fps DECIMAL(10,2) DEFAULT 0,
    frame_count INT DEFAULT 0,
    spatial_score DECIMAL(10,4) DEFAULT 0,
    temporal_score DECIMAL(10,4) DEFAULT 0,
    frequency_score DECIMAL(10,4) DEFAULT 0,
    fusion_score DECIMAL(10,4) DEFAULT 0,
    confidence DECIMAL(10,2) DEFAULT 0,
    result_label VARCHAR(100) NOT NULL,
    reason_text TEXT,
    report_filename VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_user_id FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
