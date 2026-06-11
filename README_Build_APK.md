# Cum obții APK-ul (build automat în cloud, gratuit)

APK-ul nu a putut fi compilat în mediul în care a fost generat proiectul
(lipsea Android SDK și accesul la serverele Google/Maven). În schimb, proiectul
este pregătit să se compileze singur pe **GitHub Actions**, care are deja tot ce
trebuie. Rezultatul este un fișier `app-debug.apk` pe care îl instalezi pe telefon.

## Pași

1. **Creează un repository pe GitHub** (poate fi privat).

2. **Urcă proiectul** astfel încât folderele `Android/` și `.github/` să fie în
   **rădăcina** repo-ului. Cel mai simplu, din folderul `QR_Prezenta`:

   ```bash
   cd QR_Prezenta
   git init
   git add .
   git commit -m "Aplicatie prezenta QR"
   git branch -M main
   git remote add origin https://github.com/UTILIZATORUL_TAU/NUME_REPO.git
   git push -u origin main
   ```

   (Sau prin interfața web GitHub: „Add file → Upload files”, păstrând structura.)

3. **Pornește build-ul.** La push, build-ul pornește automat. Îl poți porni și
   manual: fila **Actions** → workflow-ul **Build APK** → **Run workflow**.

4. **Descarcă APK-ul.** Când job-ul devine verde (≈ 3–6 minute), deschide-l și
   descarcă din secțiunea **Artifacts** fișierul **prezenta-qr-apk**
   (conține `app-debug.apk`).

## Instalarea pe telefon

1. Copiază `app-debug.apk` pe telefon (cablu, e-mail, drive etc.).
2. Pe telefon, permite instalarea din surse necunoscute pentru aplicația din care
   deschizi fișierul (Setări → Aplicații → acces special).
3. Deschide APK-ul și instalează.

> Este un APK **debug** (nesemnat pentru magazin), perfect pentru testare și
> prezentare. Pentru a funcționa, aplicația are nevoie de serverul PHP+MySQL
> pornit și de adresa corectă setată în `ApiService.kt` (`BASE_URL`) — vezi
> `README_Aplicatie_Mobila.md`. Dacă schimbi `BASE_URL`, refă build-ul (pasul 3).

## Alternativă: build local
Dacă ai **Android Studio**, e și mai simplu: deschizi folderul `Android/`,
aștepți sincronizarea Gradle, apoi **Build → Build Bundle(s)/APK(s) → Build APK(s)**,
sau **Run** direct pe telefon/emulator.
