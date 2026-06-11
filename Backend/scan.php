<?php
/**
 * scan.php  -  primeste codul citit dintr-un cod QR (parametrul POST "cod")
 * si decide automat daca este SOSIRE sau PLECARE:
 *
 *   - daca persoana NU are azi o inregistrare deschisa (cu sosire, fara plecare)
 *       => se creeaza o linie noua cu ora de sosire = acum   (action = "sosire")
 *   - daca persoana ARE azi o inregistrare deschisa
 *       => se completeaza ora de plecare = acum               (action = "plecare")
 *
 * Returneaza JSON: { ok, action, nume, ora, mesaj }
 */

require __DIR__ . '/config.php';

$cod = isset($_POST['cod']) ? trim($_POST['cod']) : '';

if ($cod === '') {
    echo json_encode(["ok" => false, "mesaj" => "Cod lipsa"]);
    exit;
}

try {
    $pdo = getPDO();

    // 1. Cautam persoana dupa cod; daca nu exista, o inregistram automat (util la demo)
    $st = $pdo->prepare("SELECT id, nume FROM angajati WHERE cod = ?");
    $st->execute([$cod]);
    $angajat = $st->fetch();

    if (!$angajat) {
        $ins = $pdo->prepare("INSERT INTO angajati (cod, nume) VALUES (?, ?)");
        $ins->execute([$cod, $cod]);              // numele initial = codul
        $angajatId = (int)$pdo->lastInsertId();
        $nume = $cod;
    } else {
        $angajatId = (int)$angajat['id'];
        $nume = $angajat['nume'];
    }

    $azi = date('Y-m-d');
    $acum = date('Y-m-d H:i:s');

    // 2. Exista o inregistrare deschisa azi (sosire pusa, plecare nula)?
    $st = $pdo->prepare(
        "SELECT id FROM prezenta
         WHERE angajat_id = ? AND data = ? AND ora_plecare IS NULL
         ORDER BY id DESC LIMIT 1"
    );
    $st->execute([$angajatId, $azi]);
    $deschisa = $st->fetch();

    if (!$deschisa) {
        // 3a. Nu exista -> inregistram SOSIREA
        $ins = $pdo->prepare(
            "INSERT INTO prezenta (angajat_id, data, ora_sosire) VALUES (?, ?, ?)"
        );
        $ins->execute([$angajatId, $azi, $acum]);
        $action = "sosire";
    } else {
        // 3b. Exista -> completam PLECAREA
        $upd = $pdo->prepare("UPDATE prezenta SET ora_plecare = ? WHERE id = ?");
        $upd->execute([$acum, $deschisa['id']]);
        $action = "plecare";
    }

    echo json_encode([
        "ok"     => true,
        "action" => $action,
        "nume"   => $nume,
        "ora"    => date('H:i:s')
    ]);

} catch (Exception $e) {
    echo json_encode(["ok" => false, "mesaj" => $e->getMessage()]);
}
