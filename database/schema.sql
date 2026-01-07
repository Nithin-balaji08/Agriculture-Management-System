-- Create database
CREATE DATABASE agriculture_management;
USE agriculture_management;

-- Farmers table
CREATE TABLE farmers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    phone VARCHAR(15),
    location VARCHAR(100),
    land_size DECIMAL(10,2),
    soil_type VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Farms table
CREATE TABLE farms (
    id INT AUTO_INCREMENT PRIMARY KEY,
    farmer_id INT,
    farm_name VARCHAR(100),
    crop_type VARCHAR(50),
    planting_date DATE,
    expected_harvest DATE,
    area DECIMAL(10,2),
    FOREIGN KEY (farmer_id) REFERENCES farmers(id)
);

-- Weather data table
CREATE TABLE weather_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    location VARCHAR(100),
    temperature DECIMAL(5,2),
    humidity DECIMAL(5,2),
    rainfall DECIMAL(5,2),
    forecast_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Market prices table
CREATE TABLE market_prices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    crop_name VARCHAR(50),
    market_name VARCHAR(100),
    price DECIMAL(10,2),
    unit VARCHAR(20),
    date DATE
);

-- Government schemes table
CREATE TABLE government_schemes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    scheme_name VARCHAR(200),
    description TEXT,
    eligibility TEXT,
    benefits TEXT,
    application_link VARCHAR(255)
);