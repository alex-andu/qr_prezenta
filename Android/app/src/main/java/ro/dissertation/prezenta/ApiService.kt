package ro.dissertation.prezenta

import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.Field
import retrofit2.http.FormUrlEncoded
import retrofit2.http.GET
import retrofit2.http.POST

/**
 * Definirea apelurilor catre serverul de baze de date (prin scripturile PHP).
 */
interface ApiService {

    // Trimite codul citit din QR; serverul decide daca este SOSIRE sau PLECARE.
    @FormUrlEncoded
    @POST("scan.php")
    suspend fun scan(@Field("cod") cod: String): ScanResponse

    // Returneaza prezenta de azi pentru afisare in lista.
    @GET("lista.php")
    suspend fun lista(): List<PrezentaItem>
}

/**
 * Clientul Retrofit (singleton).
 *
 * IMPORTANT - adresa serverului:
 *  - 10.0.2.2  = calculatorul gazda, vazut din EMULATORUL Android (XAMPP local).
 *  - Pe un TELEFON real inlocuieste cu IP-ul serverului din retea, ex: http://192.168.1.50/prezenta/
 */
object ApiClient {

    // <<< MODIFICA AICI adresa serverului tau >>>
    private const val BASE_URL = "http://10.0.2.2/prezenta/"

    val service: ApiService by lazy {
        Retrofit.Builder()
            .baseUrl(BASE_URL)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(ApiService::class.java)
    }
}
