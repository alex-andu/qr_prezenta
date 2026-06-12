package ro.dissertation.prezenta

import com.google.gson.Gson
import fi.iki.elonen.NanoHTTPD

/**
 * Server REST embedat, care ruleaza in interiorul aplicatiei pe 127.0.0.1.
 * Expune aceleasi puncte de acces ca un server clasic (scan.php, lista.php) si
 * raspunde in format JSON. Aplicatia se conecteaza la el ca un client obisnuit.
 *
 * Astfel, arhitectura client - server - baza de date este pastrata integral,
 * dar totul este inclus in APK (nu mai e nevoie de un server extern).
 */
class LocalServer(private val db: DbHelper, port: Int) :
    NanoHTTPD("127.0.0.1", port) {

    private val gson = Gson()

    override fun serve(session: IHTTPSession): Response {
        return try {
            when (session.uri) {
                "/scan.php" -> {
                    // Citeste corpul cererii (parametrii POST de tip formular)
                    val files = HashMap<String, String>()
                    try { session.parseBody(files) } catch (_: Exception) {}
                    val cod = session.parameters["cod"]?.firstOrNull() ?: ""
                    json(gson.toJson(db.scan(cod)))
                }
                "/lista.php" -> {
                    json(gson.toJson(db.lista()))
                }
                else -> newFixedLengthResponse(
                    Response.Status.NOT_FOUND, "text/plain", "Necunoscut"
                )
            }
        } catch (e: Exception) {
            json(gson.toJson(ScanResponse(ok = false, mesaj = e.message)))
        }
    }

    private fun json(continut: String): Response =
        newFixedLengthResponse(Response.Status.OK, "application/json; charset=utf-8", continut)
}
