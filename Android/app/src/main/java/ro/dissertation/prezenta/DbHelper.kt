package ro.dissertation.prezenta

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * Baza de date locala (SQLite) inclusa in aplicatie.
 * Joaca rolul serverului de baze de date: contine tabelele si toata logica de
 * inregistrare a prezentei. Este accesata de serverul REST embedat (LocalServer).
 */
class DbHelper(context: Context) :
    SQLiteOpenHelper(context, "prezenta.db", null, 1) {

    private val fmtData = SimpleDateFormat("yyyy-MM-dd", Locale.US)
    private val fmtDataOra = SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.US)
    private val fmtOra = SimpleDateFormat("HH:mm:ss", Locale.US)

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL(
            "CREATE TABLE angajati (" +
                "id INTEGER PRIMARY KEY AUTOINCREMENT, " +
                "cod TEXT UNIQUE NOT NULL, " +
                "nume TEXT NOT NULL)"
        )
        db.execSQL(
            "CREATE TABLE prezenta (" +
                "id INTEGER PRIMARY KEY AUTOINCREMENT, " +
                "angajat_id INTEGER NOT NULL, " +
                "data TEXT NOT NULL, " +
                "ora_sosire TEXT, " +
                "ora_plecare TEXT)"
        )
        // Cateva persoane pentru demonstratie (codurile noi se adauga automat la scanare)
        db.execSQL(
            "INSERT INTO angajati (cod, nume) VALUES " +
                "('ANG001','Pop Andrei'),('ANG002','Ionescu Maria'),('ANG003','Georgescu Vlad')"
        )
    }

    override fun onUpgrade(db: SQLiteDatabase, oldV: Int, newV: Int) {
        db.execSQL("DROP TABLE IF EXISTS prezenta")
        db.execSQL("DROP TABLE IF EXISTS angajati")
        onCreate(db)
    }

    /**
     * Inregistreaza o scanare: decide automat SOSIRE sau PLECARE.
     */
    fun scan(cod: String): ScanResponse {
        if (cod.isBlank()) return ScanResponse(ok = false, mesaj = "Cod lipsa")

        val db = writableDatabase

        // 1. Cauta persoana; daca nu exista, o creeaza (numele initial = codul)
        var angajatId: Long
        var nume: String
        db.rawQuery("SELECT id, nume FROM angajati WHERE cod = ?", arrayOf(cod)).use { c ->
            if (c.moveToFirst()) {
                angajatId = c.getLong(0)
                nume = c.getString(1)
            } else {
                val cv = ContentValues().apply {
                    put("cod", cod); put("nume", cod)
                }
                angajatId = db.insert("angajati", null, cv)
                nume = cod
            }
        }

        val azi = fmtData.format(Date())
        val acum = fmtDataOra.format(Date())

        // 2. Exista o inregistrare deschisa azi (sosire pusa, plecare nula)?
        var openId = -1L
        db.rawQuery(
            "SELECT id FROM prezenta WHERE angajat_id = ? AND data = ? " +
                "AND ora_plecare IS NULL ORDER BY id DESC LIMIT 1",
            arrayOf(angajatId.toString(), azi)
        ).use { c -> if (c.moveToFirst()) openId = c.getLong(0) }

        val action: String
        if (openId == -1L) {
            // 3a. Inregistreaza SOSIREA
            val cv = ContentValues().apply {
                put("angajat_id", angajatId); put("data", azi); put("ora_sosire", acum)
            }
            db.insert("prezenta", null, cv)
            action = "sosire"
        } else {
            // 3b. Completeaza PLECAREA
            val cv = ContentValues().apply { put("ora_plecare", acum) }
            db.update("prezenta", cv, "id = ?", arrayOf(openId.toString()))
            action = "plecare"
        }

        return ScanResponse(ok = true, action = action, nume = nume, ora = fmtOra.format(Date()))
    }

    /** Returneaza prezenta zilei curente. */
    fun lista(): List<PrezentaItem> {
        val azi = fmtData.format(Date())
        val out = ArrayList<PrezentaItem>()
        readableDatabase.rawQuery(
            "SELECT a.nume, " +
                "strftime('%H:%M', p.ora_sosire), " +
                "strftime('%H:%M', p.ora_plecare) " +
                "FROM prezenta p JOIN angajati a ON a.id = p.angajat_id " +
                "WHERE p.data = ? ORDER BY p.ora_sosire ASC",
            arrayOf(azi)
        ).use { c ->
            while (c.moveToNext()) {
                out.add(
                    PrezentaItem(
                        nume = c.getString(0),
                        ora_sosire = if (c.isNull(1)) null else c.getString(1),
                        ora_plecare = if (c.isNull(2)) null else c.getString(2)
                    )
                )
            }
        }
        return out
    }
}
