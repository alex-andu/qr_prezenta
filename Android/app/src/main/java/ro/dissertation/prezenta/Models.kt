package ro.dissertation.prezenta

/**
 * Modelele de date primite de la server (JSON -> obiecte Kotlin prin Gson).
 */

// Raspunsul la o scanare de cod QR (scan.php)
data class ScanResponse(
    val ok: Boolean,
    val action: String? = null,   // "sosire" sau "plecare"
    val nume: String? = null,
    val ora: String? = null,
    val mesaj: String? = null
)

// O linie din lista de prezenta de azi (lista.php)
data class PrezentaItem(
    val nume: String,
    val ora_sosire: String? = null,
    val ora_plecare: String? = null
)
