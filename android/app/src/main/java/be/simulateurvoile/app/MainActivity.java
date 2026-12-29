package be.simulateurvoile.app;

import android.os.Bundle;
import android.util.Log;
import android.view.InputDevice;
import android.view.KeyEvent;
import android.view.WindowManager;
import androidx.activity.OnBackPressedCallback;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.BridgeActivity;
import com.getcapacitor.ServerPath;
import java.io.File;

/** Affiche le jeu en plein écran, dans sa version la plus récente, et garde l'écran allumé. */
public class MainActivity extends BridgeActivity {
    Depot depot;

    @Override
    protected void onCreate(Bundle etat) {
        try {
            depot = new Depot(new File(getNoBackupFilesDir(), "maj"), c -> getAssets().open("public/" + c), BuildConfig.VERSION_CODE, BuildConfig.ADRESSE_MAJ);
            File jeu = depot.demarrer();
            if (jeu != null) bridgeBuilder.setServerPath(new ServerPath(ServerPath.PathType.BASE_PATH, jeu.getPath()));
        } catch (Exception e) {                                                // jamais bloquant : le jeu de l'APK démarre
            Log.e("VoileMaj", "mises à jour indisponibles", e);
            depot = null;
        }
        registerPlugin(MajPlugin.class);
        super.onCreate(etat);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        pleinEcran();
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {                                // à bord, le bouton retour ouvre la pause ; ailleurs il range l'application
                getBridge().getWebView().evaluateJavascript("!!(window.__retour && window.__retour())", r -> { if (!"true".equals(r)) moveTaskToBack(true); });
            }
        });
    }

    /** Le rond d'une manette que la page n'a pas lu deviendrait un appui sur « retour » : on l'arrête ici. */
    @Override
    public boolean dispatchKeyEvent(KeyEvent e) {
        if (e.getKeyCode() == KeyEvent.KEYCODE_BACK && (e.getSource() & InputDevice.SOURCE_GAMEPAD) == InputDevice.SOURCE_GAMEPAD) return true;
        return super.dispatchKeyEvent(e);
    }

    @Override
    public void onWindowFocusChanged(boolean actif) {
        super.onWindowFocusChanged(actif);
        if (actif) pleinEcran();
    }

    private void pleinEcran() {
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        WindowInsetsControllerCompat barres = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
        barres.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        barres.hide(WindowInsetsCompat.Type.systemBars());
    }
}
