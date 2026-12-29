#!/usr/bin/env bash
# Sur un téléphone Android virtuel (GitHub Actions) : le jeu s'affiche, se met à jour à l'ouverture, et une version
# cassée est retirée. APK d'essai construit en version 1 avec -PadresseMaj=http://10.0.2.2:8099/
set -u
APP=be.simulateurvoile.app; mkdir -p captures site; export ADRESSE=http://10.0.2.2:8099/ GITHUB_REF_NAME=essai-telephone
python3 -m http.server 8099 --directory site >/dev/null 2>&1 & SERVEUR=$!; trap 'kill $SERVEUR' EXIT
attendre() { for _ in $(seq "$2"); do adb logcat -d -s VoileMaj:V | grep -qF "$1" && { echo "OK     $3"; return 0; }; sleep 1; done; echo "ÉCHEC  $3"; cause; adb logcat -d -s VoileMaj:V chromium:I AndroidRuntime:E | tail -40; photo echec; exit 1; }
# le jeu ou Android ? Dit qui est mort le premier, de quoi, et la mémoire qui restait
cause() { echo "--- premiers morts"; adb logcat -d -b main,system,crash | grep -E "WATCHDOG|Watchdog|lowmemorykiller|lmkd|Fatal signal|FATAL EXCEPTION IN SYSTEM|Out of memory|has died|am_crash|>>> .* <<<" | head -25; echo "--- panne d’Android"; adb logcat -d -b main,system,crash | grep -A25 "FATAL EXCEPTION IN SYSTEM" | grep "AndroidRuntime" | cut -c1-220 | head -26; echo "--- mémoire"; adb shell cat /proc/meminfo | head -4; adb shell dumpsys meminfo $APP 2>/dev/null | grep -E "TOTAL|Graphics|Native Heap" | head -5; }
photo() { adb exec-out screencap -p > "captures/telephone-$1.png"; }
ouvrir() { adb logcat -c; adb shell am force-stop $APP; adb shell am start -W -n $APP/.MainActivity >/dev/null; }
version() { GITHUB_RUN_NUMBER=$1 node scripts/construire.mjs >/dev/null; }          # refait www/ avec un autre numéro

adb shell wm size 360x640; adb shell wm density 160   # sans carte graphique, un petit écran suffit
adb install -r essai.apk >/dev/null
ouvrir; attendre "jeu 0.1.1," 60 "le jeu de l'APK démarre"; attendre "affiché 0.1.1" 300 "et il s'affiche"; sleep 3; photo 1-premiere-ouverture

version 2; sed -i 's/Prends la barre/Version deux/' www/index.html; node -e '
const fs=require("fs"),c=require("crypto"),v=JSON.parse(fs.readFileSync("www/version.json")),d=fs.readFileSync("www/index.html"),f=v.fichiers.find(f=>f.c==="index.html");f.h=c.createHash("sha256").update(d).digest("hex");f.t=d.length;fs.writeFileSync("www/version.json",JSON.stringify(v))'
node scripts/publier.mjs local site
ouvrir; attendre "trouvé 0.1.2 (jeu)" 60 "la mise à jour est trouvée à l'ouverture"; attendre "affiché 0.1.2" 420 "téléchargée, appliquée et affichée sans rien toucher"; sleep 5; photo 2-mise-a-jour
ouvrir; attendre "jeu 0.1.2," 60 "toujours là à l'ouverture suivante"; attendre "affiché 0.1.2" 300 "et elle s'affiche"

version 3; sed -i 's/window.voile = {/throw new Error("version cassée"); window.voile = {/' www/index.html; node -e '
const fs=require("fs"),c=require("crypto"),v=JSON.parse(fs.readFileSync("www/version.json")),d=fs.readFileSync("www/index.html"),f=v.fichiers.find(f=>f.c==="index.html");f.h=c.createHash("sha256").update(d).digest("hex");f.t=d.length;fs.writeFileSync("www/version.json",JSON.stringify(v))'
node scripts/publier.mjs local site
# deux démarrages complets à la suite : la version en place, puis la cassée. Sans carte graphique, chacun prend 1 à 4 minutes.
ouvrir; attendre "trouvé 0.1.3 (jeu)" 60 "une version cassée arrive"; attendre "retour en arrière depuis 0.1.3" 420 "elle est retirée"; sleep 5; photo 3-retour-arriere
ouvrir; attendre "affiché 0.1.2" 300 "la version précédente est revenue"; adb logcat -d -s VoileMaj:V | grep -q "trouvé 0.1.3" && { echo "ÉCHEC  la version cassée est encore proposée"; exit 1; }

version 4; sed -i 's/"natif":"[^"]*"/"natif":"autre"/' www/version.json; node scripts/publier.mjs local site essai.apk
ouvrir; attendre "prêt 0.1.4" 120 "un changement de la partie Android télécharge l'APK"; sleep 25; photo 4-application
adb logcat -d -s VoileMaj:V | grep affiché; echo; echo "Mises à jour vérifiées sur Android $(adb shell getprop ro.build.version.release)"
