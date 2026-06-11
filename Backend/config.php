<?php
/**
 * Configurarea conexiunii la serverul de baze de date MySQL.
 * Modificati datele de mai jos in functie de serverul vostru.
 *
 * Folosim PDO cu interogari pregatite (prepared statements) pentru a
 * preveni atacurile de tip SQL Injection.
 */

$DB_HOST = "127.0.0.1";
$DB_NAME = "prezenta";
$DB_USER = "root";     // utilizatorul implicit in XAMPP
$DB_PASS = "";         // parola goala in XAMPP

function getPDO() {
    global $DB_HOST, $DB_NAME, $DB_USER, $DB_PASS;
    $dsn = "mysql:host=$DB_HOST;dbname=$DB_NAME;charset=utf8mb4";
    $optiuni = [
        PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::ATTR_EMULATE_PREPARES   => false,
    ];
    return new PDO($dsn, $DB_USER, $DB_PASS, $optiuni);
}

// Toate raspunsurile sunt in format JSON
header('Content-Type: application/json; charset=utf-8');
