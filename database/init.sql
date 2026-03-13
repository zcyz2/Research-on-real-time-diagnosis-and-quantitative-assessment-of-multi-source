CREATE DATABASE IF NOT EXISTS plant_diagnosis CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE plant_diagnosis;

CREATE TABLE IF NOT EXISTS diagnosis_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    image_path VARCHAR(500),
    temperature FLOAT,
    humidity FLOAT,
    weather_condition VARCHAR(50),
    detected_stress_type VARCHAR(100),
    severity_percentage FLOAT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
