-- =============================================
-- MEDICAL DIAGNOSIS SUPPORT SYSTEM
-- Database: medical_db
-- Run this file first in MySQL!
-- =============================================

CREATE DATABASE IF NOT EXISTS medical_db;
USE medical_db;

-- Table 1: Patients
CREATE TABLE IF NOT EXISTS patients (
    patient_id   INT PRIMARY KEY AUTO_INCREMENT,
    full_name    VARCHAR(100) NOT NULL,
    age          INT NOT NULL,
    gender       ENUM('Male','Female','Other') NOT NULL,
    blood_group  VARCHAR(5),
    contact      VARCHAR(15),
    city         VARCHAR(50),
    med_history  TEXT,
    created_at   DATETIME DEFAULT NOW()
);

-- Table 2: Doctors
CREATE TABLE IF NOT EXISTS doctors (
    doctor_id       INT PRIMARY KEY AUTO_INCREMENT,
    full_name       VARCHAR(100) NOT NULL,
    specialization  VARCHAR(100),
    contact         VARCHAR(15),
    email           VARCHAR(100)
);

-- Table 3: Symptoms
CREATE TABLE IF NOT EXISTS symptoms (
    symptom_id   INT PRIMARY KEY AUTO_INCREMENT,
    symptom_name VARCHAR(100) NOT NULL UNIQUE,
    description  TEXT
);

-- Table 4: Diseases
CREATE TABLE IF NOT EXISTS diseases (
    disease_id   INT PRIMARY KEY AUTO_INCREMENT,
    disease_name VARCHAR(100) NOT NULL,
    description  TEXT,
    severity     ENUM('Mild','Moderate','Severe','Critical')
);

-- Table 5: Disease-Symptom Mapping
CREATE TABLE IF NOT EXISTS disease_symptoms (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    disease_id  INT,
    symptom_id  INT,
    FOREIGN KEY (disease_id) REFERENCES diseases(disease_id) ON DELETE CASCADE,
    FOREIGN KEY (symptom_id) REFERENCES symptoms(symptom_id) ON DELETE CASCADE
);

-- Table 6: Diagnoses
CREATE TABLE IF NOT EXISTS diagnoses (
    diagnosis_id    INT PRIMARY KEY AUTO_INCREMENT,
    patient_id      INT,
    doctor_id       INT,
    symptoms_text   TEXT,
    ai_suggestion   TEXT,
    severity        VARCHAR(20),
    notes           TEXT,
    diagnosis_date  DATETIME DEFAULT NOW(),
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id) ON DELETE SET NULL
);

-- Table 7: Prescriptions
CREATE TABLE IF NOT EXISTS prescriptions (
    prescription_id INT PRIMARY KEY AUTO_INCREMENT,
    diagnosis_id    INT,
    medicine_name   VARCHAR(100),
    dosage          VARCHAR(50),
    duration        VARCHAR(50),
    FOREIGN KEY (diagnosis_id) REFERENCES diagnoses(diagnosis_id) ON DELETE CASCADE
);

-- =============================================
-- SAMPLE DATA
-- =============================================

INSERT INTO doctors (full_name, specialization, contact, email) VALUES
('Dr. Ahmed Raza',    'General Physician',  '03001111111', 'ahmed@medidiag.com'),
('Dr. Sara Khan',     'Cardiologist',       '03002222222', 'sara@medidiag.com'),
('Dr. Usman Ali',     'Pulmonologist',      '03003333333', 'usman@medidiag.com');

INSERT INTO symptoms (symptom_name) VALUES
('Fever'), ('Headache'), ('Cough'), ('Fatigue'),
('Chest Pain'), ('Shortness of Breath'), ('Nausea'),
('Vomiting'), ('Diarrhea'), ('Stomach Pain'),
('Back Pain'), ('Joint Pain'), ('Dizziness'),
('Rash'), ('Sore Throat'), ('Runny Nose'),
('Loss of Appetite'), ('Weight Loss'), ('Night Sweats'),
('Swollen Lymph Nodes');

INSERT INTO diseases (disease_name, description, severity) VALUES
('Common Cold',     'Viral infection of upper respiratory tract',  'Mild'),
('Influenza',       'Flu - contagious respiratory illness',         'Moderate'),
('Pneumonia',       'Infection causing lung inflammation',          'Severe'),
('Typhoid',         'Bacterial infection from contaminated food',   'Severe'),
('Dengue Fever',    'Mosquito-borne viral disease',                 'Severe'),
('Gastroenteritis', 'Stomach and intestinal inflammation',          'Moderate'),
('Hypertension',    'High blood pressure condition',                'Moderate'),
('Diabetes',        'Chronic blood sugar regulation disorder',      'Moderate'),
('COVID-19',        'Coronavirus respiratory illness',              'Severe'),
('Malaria',         'Mosquito-borne parasitic disease',             'Severe');

INSERT INTO patients (full_name, age, gender, blood_group, contact, city, med_history) VALUES
('Ahmed Khan',    28, 'Male',   'B+', '03001234567', 'Lahore',    'None'),
('Fatima Bibi',   35, 'Female', 'A+', '03009876543', 'Karachi',   'Diabetes'),
('Usman Tariq',   45, 'Male',   'O+', '03005556677', 'Islamabad', 'Hypertension');
