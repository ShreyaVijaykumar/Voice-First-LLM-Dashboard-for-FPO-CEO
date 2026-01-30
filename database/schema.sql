CREATE DATABASE IF NOT EXISTS fpo;
USE fpo;

CREATE TABLE IF NOT EXISTS localrate (
    id INT AUTO_INCREMENT PRIMARY KEY,
    commodity VARCHAR(100) NOT NULL,
    variety VARCHAR(100),
    grade VARCHAR(50),
    arrival_date DATE NOT NULL,
    local_price DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
