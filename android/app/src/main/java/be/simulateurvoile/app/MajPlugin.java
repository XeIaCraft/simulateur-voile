package be.simulateurvoile.app;

import android.content.Intent;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.util.Log;
import androidx.core.content.FileProvider;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.File;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONObject;

/**
 * Mise à jour à l'ouverture. La recherche part toute seule, sans attendre la page : une page cassée ne peut donc pas
 * empêcher la mise à jour qui la répare. La page (src/maj.js) lit etat(), affiche, et choisit le moment d'appliquer.
 *
 * Phases : recherche, a-jour, bloquee (rien de lisible sur GitHub), hors-ligne, telechargement, prete (jeu), apk-prete (application à installer), erreur.
 */
@CapacitorPlugin(name = "Maj")
public class MajPlugin extends Plugin {

    private static final String LOG = "VoileMaj";
    private static final long REPOS = 10 * 60 * 1000;
    private static final long PATIENCE = (BuildConfig.DEBUG ? 300 : 90) * 1000;   // le téléphone virtuel des essais dessine sans carte graphique

    private final ExecutorService fil = Executors.newSingleThreadExecutor();
    private final Handler ecran = new Handler(Looper.getMainLooper());
    private Depot depot;
    private File apk;
    private long derniere, depart = SystemClock.elapsedRealtime();
    private int refus;
    private volatile boolean visible = true, enCours;
    private volatile String phase = "recherche", nom = "", notes = "", message = "";
    private volatile long fait, total;

    @Override
    public void load() {
        depot = ((MainActivity) getActivity()).depot;
        if (depot == null) return;
        try {
            refus = depot.dernierRefus();
        } catch (Exception e) {
            Log.w(LOG, e);
        }
        Log.i(LOG, "jeu " + depot.actuelle().optString("nom") + ", canal " + depot.canal());
        lancer();
        surveiller();
    }

    @Override
    protected void handleOnResume() {
        visible = true;
        if (depot != null && SystemClock.elapsedRealtime() - derniere > REPOS) lancer();   // l'app revient au premier plan
    }

    @Override
    protected void handleOnPause() {
        visible = false;
    }

    private synchronized void lancer() {
        if (enCours || phase.equals("prete")) return;
        enCours = true;
        derniere = SystemClock.elapsedRealtime();
        phase = "recherche";
        fil.execute(() -> {
            try {
                Depot.Offre o = depot.chercher();
                if (o == null) {
                    phase = depot.illisible() ? "bloquee" : "a-jour";
                    return;
                }
                nom = o.nom();
                notes = o.fiche.optString("notes");
                fait = total = 0;
                phase = "telechargement";
                Log.i(LOG, "trouvé " + nom + (o.apk ? " (application)" : " (jeu)"));
                Depot.Progres p = (f, t) -> {
                    fait = f;
                    total = t;
                };
                if (o.apk) {
                    File d = new File(getContext().getCacheDir(), "maj");
                    apk = depot.telechargerApk(o, new File(d, "simulateur-voile.apk"), p);
                    phase = "apk-prete";
                } else {
                    depot.telecharger(o, p);
                    phase = "prete";
                }
                Log.i(LOG, "prêt " + nom);
            } catch (Exception e) {                                            // le jeu continue avec sa version, nouvel essai à la prochaine ouverture
                Log.w(LOG, "échec", e);
                message = String.valueOf(e.getMessage());
                phase = phase.equals("recherche") ? "hors-ligne" : "erreur";
            } finally {
                enCours = false;
            }
        });
    }

    /** Une nouvelle version qui ne se déclare pas prête est retirée. */
    private void surveiller() {
        ecran.removeCallbacksAndMessages(null);
        if (!depot.aConfirmer()) return;
        ecran.postDelayed(() -> {
            if (visible) reculer("aucun affichage");
            else surveiller();
        }, PATIENCE);
    }

    private void reculer(String cause) {
        if (!depot.aConfirmer()) return;
        try {
            Log.w(LOG, "retour en arrière depuis " + depot.actuelle().optString("nom") + " : " + cause);
            File d = depot.refuser();
            refus = depot.dernierRefus();
            phase = "a-jour";
            servir(d);
        } catch (Exception e) {
            Log.e(LOG, "retour en arrière impossible", e);
        }
    }

    private void servir(File d) {
        depart = SystemClock.elapsedRealtime();
        if (d == null) getBridge().setServerAssetPath("public");
        else getBridge().setServerBasePath(d.getPath());
    }

    @PluginMethod
    public void etat(PluginCall appel) {
        if (depot == null) {
            appel.reject("Mises à jour indisponibles");
            return;
        }
        JSONObject a = depot.actuelle();
        appel.resolve(new JSObject()
            .put("version", a.optInt("version")).put("nomActuel", a.optString("nom")).put("notesActuelles", a.optString("notes"))
            .put("canal", depot.canal()).put("application", BuildConfig.VERSION_NAME).put("refus", refus)
            .put("phase", phase).put("nom", nom).put("notes", notes).put("message", message).put("fait", fait).put("total", total));
    }

    @PluginMethod
    public void chercher(PluginCall appel) {
        lancer();
        appel.resolve();
    }

    @PluginMethod
    public void canal(PluginCall appel) {
        try {
            String c = appel.getString("canal", "stable");
            depot.canal(c);
            fil.execute(() -> {                                                // après une recherche éventuellement en cours, dont le résultat est oublié
                try {
                    depot.canal(c);
                } catch (Exception e) {
                    Log.w(LOG, e);
                }
                phase = "recherche";
                lancer();
            });
            appel.resolve();
        } catch (Exception e) {
            appel.reject(e.getMessage(), e);
        }
    }

    /** Le jeu s'affiche. */
    @PluginMethod
    public void pret(PluginCall appel) {
        try {
            depot.confirmer();
            Log.i(LOG, "affiché " + depot.actuelle().optString("nom") + ", " + (SystemClock.elapsedRealtime() - depart) / 1000 + " s");
            appel.resolve();
        } catch (Exception e) {
            appel.reject(e.getMessage(), e);
        }
    }

    /** Le jeu a planté avant de s'afficher. */
    @PluginMethod
    public void echec(PluginCall appel) {
        String cause = appel.getString("message", "");
        appel.resolve();
        ecran.post(() -> reculer(cause));
    }

    /** Relance la page avec la version téléchargée. */
    @PluginMethod
    public void appliquer(PluginCall appel) {
        ecran.post(() -> {
            try {
                File d = depot.activer();
                phase = "a-jour";
                appel.resolve();
                servir(d);
                surveiller();
            } catch (Exception e) {
                appel.reject(e.getMessage(), e);
            }
        });
    }

    /** Ouvre l'installateur d'Android sur l'APK téléchargé. */
    @PluginMethod
    public void installer(PluginCall appel) {
        if (apk == null || !apk.isFile()) {
            appel.reject("Aucune application téléchargée");
            return;
        }
        try {
            Intent i = new Intent(Intent.ACTION_VIEW);
            i.setDataAndType(FileProvider.getUriForFile(getContext(), getContext().getPackageName() + ".fileprovider", apk), "application/vnd.android.package-archive");
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
            getContext().startActivity(i);
            appel.resolve();
        } catch (Exception e) {
            appel.reject(e.getMessage(), e);
        }
    }
}
