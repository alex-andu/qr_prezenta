-- ============================================================
--  Baza de date pentru aplicatia de prezenta prin cod QR
--  Rulati acest script in phpMyAdmin (XAMPP) sau in consola MySQL.
-- ============================================================

CREATE DATABASE IF NOT EXISTS prezenta
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE prezenta;

-- Persoanele care se ponteaza (codul = continutul codului QR de pe ecuson)
CREATE TABLE IF NOT EXISTS angajati (
    id    INT AUTO_INCREMENT PRIMARY KEY,
    cod   VARCHAR(50)  NOT NULL UNIQUE,
    nume  VARCHAR(100) NOT NULL
);

-- Inregistrarile de prezenta (o linie = o zi de prezenta a unei persoane)
CREATE TABLE IF NOT EXISTS prezenta (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    angajat_id  INT NOT NULL,
    data        DATE NOT NULL,
    ora_sosire  DATETIME NULL,
    ora_plecare DATETIME NULL,
    FOREIGN KEY (angajat_id) REFERENCES angajati(id)
);

-- Cateva persoane pentru demonstratie (optional - aplicatia poate inregistra
-- automat coduri noi la prima scanare).
INSERT IGNORE INTO angajati (cod, nume) VALUES
    ('ANG001', 'Pop Andrei'),
    ('ANG002', 'Ionescu Maria'),
    ('ANG003', 'Georgescu Vlad');
