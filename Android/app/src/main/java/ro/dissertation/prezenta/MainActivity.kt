package ro.dissertation.prezenta

import android.os.Bundle
import android.widget.ArrayAdapter
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import com.journeyapps.barcodescanner.ScanContract
import com.journeyapps.barcodescanner.ScanOptions
import kotlinx.coroutines.launch
import ro.dissertation.prezenta.databinding.ActivityMainBinding

/**
 * Ecranul principal:
 *  - porneste serverul REST local (embedat) + baza de date SQLite;
 *  - buton de scanare cod QR;
 *  - lista cu prezenta zilei (citita de la serverul local);
 *  - mesaj de stare dupa fiecare scanare.
 */
class MainActivity : AppCompatActivity() {

    private lateinit var binding: ActivityMainBinding
    private val randuri = ArrayList<String>()
    private lateinit var adapter: ArrayAdapter<String>

    private lateinit var db: DbHelper
    private var server: LocalServer? = null

    // Lanseaza scannerul ZXing si primeste rezultatul
    private val scanLauncher = registerForActivityResult(ScanContract()) { result ->
        if (result.contents != null) {
            trimiteScanare(result.contents)
        } else {
            setStare("Scanare anulata")
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        adapter = ArrayAdapter(this, android.R.layout.simple_list_item_1, randuri)
        binding.listaPrezenta.adapter = adapter

        // Porneste baza de date si serverul local embedat
        db = DbHelper(this)
        try {
            server = LocalServer(db, ApiClient.PORT)
            server!!.start()
        } catch (e: Exception) {
            setStare("Nu pot porni serverul local: ${e.message}")
        }

        binding.btnScaneaza.setOnClickListener { pornesteScanner() }
        binding.btnReimprospatare.setOnClickListener { incarcaLista() }

        incarcaLista()
    }

    override fun onDestroy() {
        super.onDestroy()
        server?.stop()
    }

    private fun pornesteScanner() {
        val options = ScanOptions().apply {
            setPrompt("Indreapta camera spre codul QR")
            setBeepEnabled(true)
            setOrientationLocked(false)
            setDesiredBarcodeFormats(ScanOptions.QR_CODE)
        }
        scanLauncher.launch(options)
    }

    /** Trimite codul citit catre serverul local si afiseaza rezultatul. */
    private fun trimiteScanare(cod: String) {
        setStare("Se inregistreaza: $cod ...")
        lifecycleScope.launch {
            try {
                val r = ApiClient.service.scan(cod)
                if (r.ok) {
                    val tip = if (r.action == "sosire") "SOSIRE" else "PLECARE"
                    setStare("$tip inregistrata: ${r.nume} la ${r.ora}")
                    Toast.makeText(this@MainActivity, "$tip: ${r.nume}", Toast.LENGTH_SHORT).show()
                } else {
                    setStare("Eroare: ${r.mesaj ?: "necunoscuta"}")
                }
                incarcaLista()
            } catch (e: Exception) {
                setStare("Eroare interna: ${e.message}")
            }
        }
    }

    /** Citeste prezenta zilei de la serverul local si o afiseaza. */
    private fun incarcaLista() {
        lifecycleScope.launch {
            try {
                val lista = ApiClient.service.lista()
                randuri.clear()
                if (lista.isEmpty()) {
                    randuri.add("(nicio inregistrare azi)")
                } else {
                    for (p in lista) {
                        val sosire = p.ora_sosire ?: "--:--"
                        val plecare = p.ora_plecare ?: "--:--"
                        randuri.add("${p.nume}\n   Sosire: $sosire   Plecare: $plecare")
                    }
                }
                adapter.notifyDataSetChanged()
            } catch (e: Exception) {
                setStare("Nu pot incarca lista: ${e.message}")
            }
        }
    }

    private fun setStare(text: String) {
        binding.txtStare.text = text
    }
}
