CREATE TABLE IF NOT EXISTS waste_emissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    record_date DATE NOT NULL,
    city VARCHAR(100) NOT NULL,
    waste_tons FLOAT NOT NULL,
    energy_mwh FLOAT NOT NULL,
    transport_km FLOAT NOT NULL,
    co2_emission FLOAT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    fullname VARCHAR(150),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
