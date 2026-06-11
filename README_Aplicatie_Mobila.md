# Aplicație mobilă – Pontaj prin cod QR (Android + MySQL)

Aplicație Android care scanează un cod QR (ecuson) și înregistrează automat
**ora de sosire** și **ora de plecare** într-o bază de date MySQL, prin
intermediul unui server PHP.

## Componente
- `Android/`  – proiectul Android Studio (Kotlin)
- `Backend/`  – scripturile PHP + schema bazei de date
- `Backend/coduri_qr_demo/` – coduri QR gata de printat pentru demonstrație

## Cum funcționează (pe scurt)
1. Utilizatorul apasă **SCANEAZĂ COD QR** → se deschide camera (bibliotecă ZXing).
2. Codul citit este trimis prin HTTP (Retrofit) către `scan.php`.
3. Serverul decide singur: dacă persoana nu are o sesiune deschisă azi → înregistrează
   **sosirea**; dacă are → completează **plecarea**.
4. Aplicația reîncarcă și afișează lista de prezență a zilei (`lista.php`).

## Pasul 1 – Serverul (XAMPP, cel mai simplu)
1. Instalează **XAMPP** și pornește **Apache** + **MySQL**.
2. Copiază folderul `Backend/` în `xampp/htdocs/` și redenumește-l `prezenta`
   (cale finală: `xampp/htdocs/prezenta/scan.php`).
3. Deschide **phpMyAdmin** → fila *Import* → importă `schema.sql`
   (creează baza de date `prezenta` și 3 persoane demo).
4. Test în browser: `http://localhost/prezenta/lista.php` → trebuie să afișeze `[]`.

> Pe Linux poți folosi în loc Apache+PHP+MariaDB instalate direct;
> datele de conectare se modifică în `Backend/config.php`.

## Pasul 2 – Aplicația Android
1. Deschide folderul `Android/` în **Android Studio** și lasă-l să facă *Gradle Sync*
   (descarcă singur dependențele și wrapper-ul Gradle).
2. Setează adresa serverului în `ApiService.kt`, constanta `BASE_URL`:
   - **Emulator** + XAMPP pe același PC → `http://10.0.2.2/prezenta/` (deja setat).
   - **Telefon real** → IP-ul calculatorului din rețea, ex. `http://192.168.1.50/prezenta/`.
3. Rulează pe emulator sau pe telefon (cu *USB debugging*).
4. Acordă permisiunea de **cameră** la prima scanare.

## Pasul 3 – Demonstrație
- Deschide imaginile din `Backend/coduri_qr_demo/` (ANG001/002/003) pe ecran sau printate.
- Scanează un cod → apare „SOSIRE”. Scanează din nou același cod → „PLECARE”.
- Lista de jos arată ora de sosire și de plecare.

## Tehnologii
Kotlin · Retrofit + Gson · ZXing (scanare QR) · PHP (PDO, prepared statements) · MySQL.
