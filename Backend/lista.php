<?php
/**
 * lista.php  -  returneaza prezenta zilei curente, ordonata dupa ora de sosire.
 * Format JSON: [ { nume, ora_sosire, ora_plecare }, ... ]
 */

require __DIR__ . '/config.php';

try {
    $pdo = getPDO();
    $azi = date('Y-m-d');

    $st = $pdo->prepare(
        "SELECT a.nume,
                TIME_FORMAT(p.ora_sosire, '%H:%i')  AS ora_sosire,
                TIME_FORMAT(p.ora_plecare, '%H:%i') AS ora_plecare
         FROM prezenta p
         JOIN angajati a ON a.id = p.angajat_id
         WHERE p.data = ?
         ORDER BY p.ora_sosire ASC"
    );
    $st->execute([$azi]);

    echo json_encode($st->fetchAll(), JSON_UNESCAPED_UNICODE);

} catch (Exception $e) {
    echo json_encode([]);
}
