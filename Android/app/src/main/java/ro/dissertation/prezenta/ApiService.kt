package ro.dissertation.prezenta

import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.Field
import retrofit2.http.FormUrlEncoded
import retrofit2.http.GET
import retrofit2.http.POST

/**
 * Apelurile catre server (serverul ruleaza local, in interiorul aplicatiei).
 */
interface ApiService {

    @FormUrlEncoded
    @POST("scan.php")
    suspend fun scan(@Field("cod") cod: String): ScanResponse

    @GET("lista.php")
    suspend fun lista(): List<PrezentaItem>
}

/**
 * Clientul Retrofit. Comunica cu serverul embedat de pe 127.0.0.1.
 */
object ApiClient {
    // Portul pe care porneste serverul local (vezi MainActivity)
    const val PORT = 8089
    private const val BASE_URL = "http://127.0.0.1:$PORT/"

    val service: ApiService by lazy {
        Retrofit.Builder()
            .baseUrl(BASE_URL)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(ApiService::class.java)
    }
}
