package be.simulateurvoile.app;

import static org.junit.Assert.*;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.MessageDigest;
import java.util.*;
import org.json.*;
import org.junit.*;
import org.junit.rules.TemporaryFolder;

/** Joue les mises à jour contre un faux GitHub : tout ce qui peut mal se passer sur le téléphone de quelqu'un. */
public class DepotTest {

    @Rule public TemporaryFolder tmp = new TemporaryFolder();
    final Map<String, byte[]> site = Collections.synchronizedMap(new HashMap<>());
    final List<String> demandes = Collections.synchronizedList(new ArrayList<>());
    ServerSocket serveur;
    Thread fil;
    String url;
    Map<String, String> livre = jeu("index.html", "jeu 10", "three.js", "bibliothèque", "ressources/winch.glb", "winch");

    @Before public void ouvrir() throws Exception {
        serveur = new ServerSocket(0, 50, InetAddress.getByName("127.0.0.1"));
        fil = new Thread(() -> {
            while (!serveur.isClosed()) {
                try (Socket c = serveur.accept()) {
                    BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream(), StandardCharsets.UTF_8));
                    String p = r.readLine().split(" ")[1];
                    while (!r.readLine().isEmpty()) { /* en-têtes */ }
                    demandes.add(p);
                    byte[] b = site.get(p);
                    OutputStream o = c.getOutputStream();
                    o.write(((b == null ? "HTTP/1.1 404 Absent" : "HTTP/1.1 200 OK") + "\r\nContent-Length: " + (b == null ? 0 : b.length) + "\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.UTF_8));
                    if (b != null) o.write(b);
                    o.flush();
                } catch (IOException e) { /* fermé */ }
            }
        });
        fil.start();
        url = "http://127.0.0.1:" + serveur.getLocalPort() + "/";
    }

    @After public void fermer() throws Exception { serveur.close(); fil.join(); }                       // le port n'est rendu qu'à la fin du fil

    static Map<String, String> jeu(String... s) {
        Map<String, String> m = new LinkedHashMap<>();
        for (int i = 0; i < s.length; i += 2) m.put(s[i], s[i + 1]);
        return m;
    }

    static String sha(String s) {
        try {
            StringBuilder r = new StringBuilder();
            for (byte b : MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8))) r.append(String.format("%02x", b));
            return r.toString();
        } catch (Exception e) { throw new RuntimeException(e); }
    }

    JSONObject fiche(int v, String canal, String natif, Map<String, String> f) throws Exception {
        JSONArray l = new JSONArray();
        for (Map.Entry<String, String> e : f.entrySet()) l.put(new JSONObject().put("c", e.getKey()).put("h", sha(e.getValue())).put("t", e.getValue().getBytes(StandardCharsets.UTF_8).length));
        return new JSONObject().put("version", v).put("nom", "0.1." + v).put("canal", canal).put("natif", natif).put("base", url + "f/").put("fichiers", l);
    }

    void publier(int v, String canal, String natif, Map<String, String> f) throws Exception {
        for (String s : f.values()) site.put("/f/" + sha(s), s.getBytes(StandardCharsets.UTF_8));
        site.put("/maj-apk", ("apk " + v).getBytes(StandardCharsets.UTF_8));
        site.put("/" + canal + "/maj.json", fiche(v, canal, natif, f).put("apk", new JSONObject().put("url", url + "maj-apk").put("h", sha("apk " + v)).put("t", 6)).toString().getBytes(StandardCharsets.UTF_8));
    }

    Depot depot(int apk, String canal, String natif) throws Exception {
        Map<String, String> f = new HashMap<>(livre);
        f.put("version.json", fiche(apk, canal, natif, livre).toString());
        return new Depot(new File(tmp.getRoot(), "maj"), c -> {
            if (!f.containsKey(c)) throw new FileNotFoundException(c);
            return new ByteArrayInputStream(f.get(c).getBytes(StandardCharsets.UTF_8));
        }, apk, url);
    }

    static String lire(File d, String c) throws Exception { return new String(Files.readAllBytes(new File(d, c).toPath()), StandardCharsets.UTF_8); }
    long telecharges() { return demandes.stream().filter(p -> p.startsWith("/f/")).count(); }

    @Test public void aJour() throws Exception {
        Depot d = depot(10, "stable", "n1");
        assertNull(d.demarrer());
        assertNull("rien de publié", d.chercher());
        assertTrue("dépôt privé : ne pas dire « à jour »", d.illisible());
        publier(10, "stable", "n1", livre);
        assertNull("même version", d.chercher());
        assertFalse(d.illisible());
        publier(9, "stable", "n1", livre);
        assertNull("version plus ancienne", d.chercher());
    }

    @Test public void miseAJourCompleteEnNeTelechargeantQueLeNouveau() throws Exception {
        Depot d = depot(10, "essai", "n1");
        d.demarrer();
        publier(11, "essai", "n1", jeu("index.html", "jeu 11", "three.js", "bibliothèque", "ressources/winch.glb", "winch", "ressources/roue.glb", "roue"));
        Depot.Offre o = d.chercher();
        assertEquals(11, o.version);
        assertFalse(o.apk);
        long[] vu = new long[2];
        d.telecharger(o, (f, t) -> { vu[0] = f; vu[1] = t; });
        assertEquals("seuls les deux fichiers changés", 2, telecharges());
        assertEquals(vu[1], vu[0]);
        File v = d.activer();
        assertEquals("jeu 11", lire(v, "index.html"));
        assertEquals("winch", lire(v, "ressources/winch.glb"));
        d.confirmer();
        Depot d2 = depot(10, "essai", "n1");
        assertEquals(v, d2.demarrer());
        assertEquals(11, d2.actuelle().getInt("version"));
        assertNull(d2.chercher());
    }

    @Test public void prisePendantUnePartieElleServiraALaProchaineOuverture() throws Exception {
        Depot d = depot(10, "stable", "n1");
        d.demarrer();
        publier(11, "stable", "n1", jeu("index.html", "jeu 11"));
        d.telecharger(d.chercher(), null);
        assertEquals("jeu 11", lire(depot(10, "stable", "n1").demarrer(), "index.html"));
    }

    @Test public void versionCasseeRefuseeApresDeuxDemarrages() throws Exception {
        Depot d = depot(10, "stable", "n1");
        d.demarrer();
        publier(11, "stable", "n1", jeu("index.html", "jeu 11"));
        d.telecharger(d.chercher(), null);
        d.activer();
        d.confirmer();
        publier(12, "stable", "n1", jeu("index.html", "cassé"));
        d.telecharger(d.chercher(), null);
        d.activer();                                                           // premier lancement, jamais confirmé
        assertEquals("cassé", lire(depot(10, "stable", "n1").demarrer(), "index.html"));
        Depot d3 = depot(10, "stable", "n1");
        assertEquals("retour à la précédente", "jeu 11", lire(d3.demarrer(), "index.html"));
        assertEquals(12, d3.dernierRefus());
        assertEquals("annoncé une seule fois", 0, d3.dernierRefus());
        assertNull("la version cassée n'est plus proposée", d3.chercher());
        publier(13, "stable", "n1", jeu("index.html", "jeu 13"));
        assertEquals("la suivante l'est", 13, d3.chercher().version);
    }

    @Test public void versionCasseeSansPrecedenteRevientACelleDeLApk() throws Exception {
        Depot d = depot(10, "stable", "n1");
        d.demarrer();
        publier(11, "stable", "n1", jeu("index.html", "cassé"));
        d.telecharger(d.chercher(), null);
        d.activer();
        assertTrue(d.aConfirmer());
        assertNull(d.refuser());
        assertEquals(10, d.actuelle().getInt("version"));
        assertNull(depot(10, "stable", "n1").demarrer());
    }

    @Test public void fichierAbimeRienNeChange() throws Exception {
        Depot d = depot(10, "stable", "n1");
        d.demarrer();
        publier(11, "stable", "n1", jeu("index.html", "jeu 11", "a.glb", "modèle"));
        site.put("/f/" + sha("modèle"), "tronqué".getBytes(StandardCharsets.UTF_8));
        Depot.Offre o = d.chercher();
        try { d.telecharger(o, null); fail("aurait dû être refusé"); } catch (IOException e) { assertTrue(e.getMessage().contains("abîmé")); }
        assertNull(depot(10, "stable", "n1").demarrer());
        site.put("/f/" + sha("modèle"), "modèle".getBytes(StandardCharsets.UTF_8));
        demandes.clear();
        d.telecharger(o, null);
        assertEquals("reprend sans retélécharger index.html", 1, telecharges());
        assertEquals("modèle", lire(d.activer(), "a.glb"));
    }

    @Test public void cheminHorsDuDossierRefuse() throws Exception {
        Depot d = depot(10, "stable", "n1");
        d.demarrer();
        publier(11, "stable", "n1", jeu("../../piege", "x"));
        try { d.telecharger(d.chercher(), null); fail(); } catch (IOException e) { assertTrue(e.getMessage().contains("refusé")); }
    }

    @Test public void partieAndroidChangeeDemandeLApk() throws Exception {
        Depot d = depot(10, "stable", "n1");
        d.demarrer();
        publier(11, "stable", "n2", jeu("index.html", "jeu 11"));
        Depot.Offre o = d.chercher();
        assertTrue(o.apk);
        File a = d.telechargerApk(o, new File(tmp.getRoot(), "x.apk"), null);
        assertEquals("apk 11", new String(Files.readAllBytes(a.toPath())));
        demandes.clear();
        d.telechargerApk(o, a, null);
        assertTrue("déjà là : pas retéléchargé", demandes.isEmpty());
    }

    @Test public void nouvelApkReprendSaVersionEtGardeLeCanal() throws Exception {
        Depot d = depot(10, "stable", "n1");
        d.demarrer();
        d.canal("essai");
        publier(11, "stable", "n1", jeu("index.html", "jeu 11"));
        d.telecharger(d.chercher(), null);
        d.activer();
        d.confirmer();
        Depot d2 = depot(12, "stable", "n2");
        assertNull(d2.demarrer());
        assertEquals(12, d2.actuelle().getInt("version"));
        assertEquals("essai", d2.canal());
        assertFalse(new File(tmp.getRoot(), "maj/v11").exists());
    }

    @Test public void canaux() throws Exception {
        Depot d = depot(10, "stable", "n1");
        d.demarrer();
        publier(11, "essai", "n1", jeu("index.html", "essai 11"));
        assertNull("stable ne voit pas les essais", d.chercher());
        d.canal("essai");
        assertEquals(11, d.chercher().version);
        publier(12, "stable", "n1", jeu("index.html", "stable 12"));
        assertEquals("essai prend la plus récente des deux", 12, d.chercher().version);
        publier(9, "stable", "n1", jeu("index.html", "stable 9"));
        d.telecharger(d.chercher(), null);
        d.activer();
        d.confirmer();
        d.canal("stable");
        assertEquals("quitter les essais ramène à la stable", 9, d.chercher().version);
    }

    @Test public void sansReseau() throws Exception {
        Depot d = depot(10, "stable", "n1");
        d.demarrer();
        fermer();
        try { d.chercher(); fail(); } catch (IOException e) { /* le jeu continue avec sa version */ }
        assertNull(d.dossierActuel());
    }
}
