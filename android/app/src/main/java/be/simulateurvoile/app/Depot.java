package be.simulateurvoile.app;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HashMap;
import java.util.Map;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * Versions du jeu présentes sur le téléphone. Aucune dépendance à Android : testé par DepotTest.
 *
 * L'APK contient une version du jeu. Les mises à jour sont des dossiers « v12 » à côté, chacun complet. Une version
 * téléchargée est vérifiée fichier par fichier, puis mise en service ; si elle ne se déclare pas prête
 * (confirmer()), elle est refusée et la précédente revient.
 */
public class Depot {

    /** Fichiers du jeu livrés dans l'APK. */
    public interface Origine {
        InputStream ouvrir(String chemin) throws IOException;
    }

    public interface Progres {
        void avance(long fait, long total);
    }

    /** Une version trouvée en ligne. apk : la partie Android a changé, il faut installer un nouvel APK. */
    public static class Offre {
        public final JSONObject fiche;
        public final int version;
        public final boolean apk;

        Offre(JSONObject fiche, boolean apk) {
            this.fiche = fiche;
            this.version = fiche.optInt("version");
            this.apk = apk;
        }

        public String nom() {
            return fiche.optString("nom");
        }
    }

    static final int DEMARRAGES_MAX = 2;

    private final File dossier;
    private final Origine origine;
    private final String base;
    private final int versionApk;
    private final JSONObject livree;
    private JSONObject etat;

    /** base : adresse des versions publiées, par exemple https://github.com/x/y/releases/download/ */
    private volatile boolean illisible;

    public Depot(File dossier, Origine origine, int versionApk, String base) throws IOException, JSONException {
        this.dossier = dossier;
        this.origine = origine;
        this.versionApk = versionApk;
        this.base = base;
        if (!dossier.isDirectory() && !dossier.mkdirs()) throw new IOException("Dossier impossible à créer : " + dossier);
        try (InputStream f = origine.ouvrir("version.json")) {
            livree = new JSONObject(texte(f));
        }
        try (InputStream f = new FileInputStream(new File(dossier, "etat.json"))) {
            etat = new JSONObject(texte(f));
        } catch (IOException | JSONException e) {
            etat = new JSONObject();
        }
    }

    // ===== Démarrage =====

    /** Choisit la version à lancer. Rend son dossier, ou null pour celle de l'APK. */
    public synchronized File demarrer() throws IOException, JSONException {
        if (etat.optInt("apk") != versionApk) {                                // nouvel APK : sa version du jeu fait foi
            JSONObject neuf = new JSONObject().put("apk", versionApk);
            if (etat.has("canal")) neuf.put("canal", etat.getString("canal"));
            etat = neuf;
            vider(null, null);
        }
        if (etat.has("attente")) mettreEnService(etat.getInt("attente"));
        if (etat.has("actuelle") && fiche(etat.getInt("actuelle")) == null) etat.remove("actuelle");
        if (etat.has("actuelle") && !etat.optBoolean("confirmee")) {
            if (etat.optInt("demarrages") >= DEMARRAGES_MAX) refuser();
            else etat.put("demarrages", etat.optInt("demarrages") + 1);
        }
        ecrire();
        return dossierActuel();
    }

    /** Le jeu s'affiche : la version en service est bonne. */
    public synchronized void confirmer() throws IOException, JSONException {
        if (etat.optBoolean("confirmee") || !etat.has("actuelle")) return;
        etat.put("confirmee", true).put("demarrages", 0);
        ecrire();
        vider(etat.getInt("actuelle"), etat.has("precedente") ? etat.getInt("precedente") : null);
    }

    public synchronized boolean aConfirmer() {
        return etat.has("actuelle") && !etat.optBoolean("confirmee");
    }

    /** La version en service ne démarre pas : retour à la précédente. Rend le dossier à lancer, ou null pour l'APK. */
    public synchronized File refuser() throws IOException, JSONException {
        int mauvaise = etat.getInt("actuelle");
        JSONArray refusees = etat.optJSONArray("refusees");
        etat.put("refusees", (refusees == null ? new JSONArray() : refusees).put(mauvaise)).put("refus", mauvaise);
        etat.remove("actuelle");
        if (etat.has("precedente") && fiche(etat.getInt("precedente")) != null) etat.put("actuelle", etat.getInt("precedente"));
        etat.remove("precedente");
        etat.put("confirmee", true).put("demarrages", 0);
        ecrire();
        supprimer(new File(dossier, "v" + mauvaise));
        return dossierActuel();
    }

    public synchronized File dossierActuel() {
        return etat.has("actuelle") ? new File(dossier, "v" + etat.optInt("actuelle")) : null;
    }

    public synchronized JSONObject actuelle() {
        JSONObject f = etat.has("actuelle") ? fiche(etat.optInt("actuelle")) : null;
        return f == null ? livree : f;
    }

    /** Numéro de la dernière version refusée, une seule fois (0 si aucune). */
    public synchronized int dernierRefus() throws IOException {
        int n = etat.optInt("refus");
        if (n > 0) {
            etat.remove("refus");
            ecrire();
        }
        return n;
    }

    // ===== Canal : « stable » ou « essai » =====

    public synchronized String canal() {
        return etat.optString("canal", livree.optString("canal", "stable"));
    }

    public synchronized void canal(String c) throws IOException, JSONException {
        etat.put("canal", "essai".equals(c) ? "essai" : "stable");
        etat.remove("attente");
        ecrire();
    }

    // ===== Recherche et téléchargement =====

    /** Vrai si la dernière recherche n'a trouvé aucune version : GitHub répond « introuvable » quand le dépôt est privé. */
    public boolean illisible() {
        return illisible;
    }

    /** Interroge les versions publiées. Rend null si le jeu est à jour. Lève IOException sans réseau. */
    public Offre chercher() throws IOException, JSONException {
        JSONObject trouvee = null;
        boolean essai = "essai".equals(canal());
        for (String c : essai ? new String[] { "essai", "stable" } : new String[] { "stable" }) {
            JSONObject f = publiee(c);
            if (f != null && (trouvee == null || f.getInt("version") > trouvee.getInt("version"))) trouvee = f;
        }
        illisible = trouvee == null;
        if (illisible) return null;
        int v = trouvee.getInt("version"), ici = actuelle().getInt("version");
        // On ne recule que pour quitter les essais et revenir à la version stable.
        boolean retour = !essai && v < ici && "essai".equals(actuelle().optString("canal"));
        if (v == ici || (v < ici && !retour) || refusee(v)) return null;
        boolean apk = !trouvee.getString("natif").equals(livree.getString("natif"));
        if (apk && (v <= versionApk || trouvee.optJSONObject("apk") == null)) return null;   // Android n'installe jamais un APK plus ancien
        return new Offre(trouvee, apk);
    }

    private JSONObject publiee(String canal) throws IOException, JSONException {
        try (InputStream f = ouvrir(base + canal + "/maj.json")) {
            return new JSONObject(texte(f));
        } catch (FileNotFoundException e) {
            return null;                                                       // rien de publié, ou publication en cours
        }
    }

    /** Prépare le dossier complet de la version : reprend ce que le téléphone a déjà, télécharge le reste. */
    public void telecharger(Offre o, Progres p) throws IOException, JSONException {
        JSONArray liste = o.fiche.getJSONArray("fichiers");
        JSONObject ici = actuelle();
        File dossierIci = dossierActuel(), reserve = new File(dossier, "reserve"), tmp = new File(dossier, "v" + o.version + ".tmp");
        Map<String, String> presents = new HashMap<>();
        JSONArray l = ici.getJSONArray("fichiers");
        for (int i = 0; i < l.length(); i++) presents.put(l.getJSONObject(i).getString("h"), l.getJSONObject(i).getString("c"));
        long total = 0, fait = 0;
        for (int i = 0; i < liste.length(); i++) {
            JSONObject f = liste.getJSONObject(i);
            if (!presents.containsKey(f.getString("h"))) total += f.getLong("t");
        }
        if (dossier.getUsableSpace() < 3 * total + 20_000_000L) throw new IOException("Place insuffisante sur le téléphone");
        supprimer(tmp);
        for (int i = 0; i < liste.length(); i++) {
            JSONObject f = liste.getJSONObject(i);
            String chemin = f.getString("c"), h = f.getString("h");
            if (chemin.startsWith("/") || chemin.contains("..") || chemin.contains("\\") || !h.matches("[0-9a-f]{64}")) throw new IOException("Fichier refusé : " + chemin);
            File cible = new File(tmp, chemin);
            if (presents.containsKey(h)) {
                String c = presents.get(h);
                boolean bon;
                try (InputStream e = dossierIci == null ? origine.ouvrir(c) : new FileInputStream(new File(dossierIci, c))) {
                    bon = h.equals(copier(e, cible, null, 0, 0));
                }
                if (bon) continue;                                             // copie abîmée : on la télécharge
            }
            File r = new File(reserve, h);                                     // un téléchargement interrompu reprend au fichier suivant
            if (!r.isFile()) {
                File part = new File(reserve, h + ".part");
                try (InputStream e = ouvrir(o.fiche.getString("base") + h)) {
                    if (!h.equals(copier(e, part, p, fait, total))) throw new IOException("Fichier abîmé : " + chemin);
                }
                if (!part.renameTo(r)) throw new IOException("Écriture impossible : " + chemin);
            }
            fait += f.getLong("t");
            if (p != null) p.avance(fait, total);
            try (InputStream e = new FileInputStream(r)) {
                copier(e, cible, null, 0, 0);
            }
        }
        ecrire(new File(tmp, "version.json"), o.fiche.toString());
        File fini = new File(dossier, "v" + o.version);
        synchronized (this) {
            supprimer(fini);
            if (!tmp.renameTo(fini)) throw new IOException("Écriture impossible : " + fini);
            etat.put("attente", o.version);
            ecrire();
        }
        supprimer(reserve);
    }

    /** Télécharge l'APK de la version et le vérifie. */
    public File telechargerApk(Offre o, File cible, Progres p) throws IOException, JSONException {
        JSONObject a = o.fiche.getJSONObject("apk");
        String h = a.getString("h");
        if (cible.isFile()) {
            try (InputStream e = new FileInputStream(cible)) {
                if (h.equals(empreinte(e))) return cible;
            }
        }
        File part = new File(cible.getPath() + ".part");
        try (InputStream e = ouvrir(a.getString("url"))) {
            if (!h.equals(copier(e, part, p, 0, a.getLong("t")))) throw new IOException("Application abîmée");
        }
        supprimer(cible);
        if (!part.renameTo(cible)) throw new IOException("Écriture impossible : " + cible);
        return cible;
    }

    /** Met en service la version téléchargée. Rend son dossier. */
    public synchronized File activer() throws IOException, JSONException {
        if (!etat.has("attente")) throw new IOException("Aucune version en attente");
        mettreEnService(etat.getInt("attente"));
        etat.put("demarrages", 1);
        ecrire();
        return dossierActuel();
    }

    private void mettreEnService(int v) throws JSONException {
        etat.remove("attente");
        if (fiche(v) == null) return;
        etat.remove("precedente");
        if (etat.has("actuelle")) etat.put("precedente", etat.getInt("actuelle"));
        etat.put("actuelle", v).put("confirmee", false).put("demarrages", 0);
    }

    // ===== Outils =====

    private boolean refusee(int v) {
        JSONArray r = etat.optJSONArray("refusees");
        for (int i = 0; r != null && i < r.length(); i++) if (r.optInt(i) == v) return true;
        return false;
    }

    /** Fiche d'une version installée, ou null si elle est absente ou faite pour une autre partie Android. */
    private JSONObject fiche(int v) {
        try (InputStream f = new FileInputStream(new File(dossier, "v" + v + "/version.json"))) {
            JSONObject j = new JSONObject(texte(f));
            return j.getString("natif").equals(livree.getString("natif")) ? j : null;
        } catch (IOException | JSONException e) {
            return null;
        }
    }

    private void vider(Integer a, Integer b) {
        File[] l = dossier.listFiles();
        for (File f : l == null ? new File[0] : l) {
            String n = f.getName();
            if (f.isDirectory() && !n.equals("v" + a) && !n.equals("v" + b)) supprimer(f);
        }
    }

    private void ecrire() throws IOException {
        ecrire(new File(dossier, "etat.json"), etat.toString());
    }

    private static void ecrire(File cible, String s) throws IOException {
        File t = new File(cible.getPath() + ".tmp");
        try (OutputStream o = new FileOutputStream(t)) {
            o.write(s.getBytes(StandardCharsets.UTF_8));
        }
        if (!t.renameTo(cible)) throw new IOException("Écriture impossible : " + cible);
    }

    private static InputStream ouvrir(String adresse) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL(adresse).openConnection();
        c.setConnectTimeout(8000);
        c.setReadTimeout(20000);
        c.setUseCaches(false);
        int code = c.getResponseCode();
        if (code == 404) throw new FileNotFoundException(adresse);
        if (code != 200) throw new IOException("Réponse " + code + " : " + adresse);
        return c.getInputStream();
    }

    private static String texte(InputStream e) throws IOException {
        ByteArrayOutputStream s = new ByteArrayOutputStream();
        byte[] t = new byte[8192];
        for (int n; (n = e.read(t)) > 0;) s.write(t, 0, n);
        return new String(s.toByteArray(), StandardCharsets.UTF_8);
    }

    /** Copie et rend l'empreinte SHA-256 de ce qui a été écrit. */
    private static String copier(InputStream e, File cible, Progres p, long deja, long total) throws IOException {
        File d = cible.getParentFile();
        if (!d.isDirectory() && !d.mkdirs()) throw new IOException("Dossier impossible à créer : " + d);
        MessageDigest m = sha();
        try (OutputStream o = new FileOutputStream(cible)) {
            byte[] t = new byte[65536];
            long fait = deja;
            for (int n; (n = e.read(t)) > 0;) {
                o.write(t, 0, n);
                m.update(t, 0, n);
                fait += n;
                if (p != null) p.avance(fait, total);
            }
        }
        return hexa(m.digest());
    }

    private static String empreinte(InputStream e) throws IOException {
        MessageDigest m = sha();
        byte[] t = new byte[65536];
        for (int n; (n = e.read(t)) > 0;) m.update(t, 0, n);
        return hexa(m.digest());
    }

    private static MessageDigest sha() throws IOException {
        try {
            return MessageDigest.getInstance("SHA-256");
        } catch (java.security.NoSuchAlgorithmException e) {
            throw new IOException(e);
        }
    }

    private static String hexa(byte[] b) {
        StringBuilder s = new StringBuilder();
        for (byte x : b) s.append(Character.forDigit((x >> 4) & 15, 16)).append(Character.forDigit(x & 15, 16));
        return s.toString();
    }

    private static void supprimer(File f) {
        File[] l = f.listFiles();
        if (l != null) for (File x : l) supprimer(x);
        f.delete();
    }
}
