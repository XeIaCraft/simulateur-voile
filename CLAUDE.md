# Simulateur de voile

Simulateur 3D réaliste pour apprendre la voile, en application Android, avec un mode VR. Tout est en français : interface, commentaires, commits, échanges.

## La personne

- Elle n'a **pas d'ordinateur**. Elle travaille uniquement depuis un téléphone Android (onglet Code de l'app Claude). Ne lui demande jamais de lancer une commande, d'ouvrir un terminal ou d'utiliser Android Studio.
- Elle teste chaque version en installant l'APK de la page Releases. Tu ne vois pas son écran : demande-lui des captures ou des impressions précises quand c'est utile.
- Objectif exprimé : un réalisme maximal, « comme si on était dans le bateau », avec winchs, enrouleurs et manœuvres à leur vraie place, et des bateaux jusqu'à deux mâts.
- Réponds court, montre des images. Dis franchement ce qui n'est pas testé ou pas réaliste.

## Commandes

```bash
npm ci                               # dépendances (Node 22)
npm run build                        # src/ -> www/index.html (app) et dist/artefact.html (page web)
npm test                             # `PART=2/3 npm test` : le deuxième tiers seulement, comme sur GitHub ; tout : physique, écran de mise à jour, 43 leçons sur 8 bateaux, carte et relèvements, bouts, image de chaque bateau, permis
node tests/lecons.mjs croiseur 14,20 # une partie seulement
node tests/permis.mjs cas brume,nuit # permis : questions, series, scenes (0/4 : premier quart ; nav,port : ces familles), cas ou fautes
node tests/terre.mjs port,large       # monde réel sur une carte inventée, sans réseau : maree, port, large, absence
node tests/cotes.mjs                  # falaises, roche du pays, arbres d'après l'image du ciel, relief de secours
node tests/souffle.mjs                # vent du relief : île calculée à part, puis dévent et rafales sous une falaise dans le jeu
node scripts/marees.mjs; node scripts/arbres.mjs; node scripts/voisins.mjs; node scripts/balises.mjs   # refaire marees.bin, balises.bin (long : un carré toutes les 30 s et plus), l'atlas des arbres, les bateaux des ports (l'en-tête de chaque script dit ce qu'il lui faut)
node tests/avaries.mjs               # ce qui casse, fuit et fatigue, avec les réparations
node tests/homme.mjs                 # longe, chutes, homme à la mer sur les habitables
node tests/peche.mjs                 # casiers, hélice prise, plongée au couteau, algues dans le filtre, tour qui mord sur le winch
node tests/mature.mjs                # drisse qui s'use et qui casse, balancine à la place, montée au mât en chaise sur les six grands bateaux
node tests/vue.mjs                   # vue réelle : vrais appuis et glissés, aucune chose à l'écran, les huit bateaux
node tests/captures.mjs winch        # images dans captures/, à regarder avec Read
pip install bpy==5.3.1               # Blender en module Python (Python 3.13), aucun GPU
python3 blender/winch.py 640 400 24 /tmp/essai.jpg   # rendu de contrôle, environ 12 s
python3 blender/winch_jeu.py 1024 && node scripts/ressources.mjs winch   # modèle du jeu : Blender, cuisson, puis ressources/winch.glb
python3 blender/textures.py; python3 blender/cockpit.py /tmp/ck.jpg   # teck et antidérapant (à faire en premier), puis le cockpit du croiseur ; avec un nom d'image, quatre rendus en plus
python3 blender/barre.py /tmp/ba.jpg   # les quatre postes de barre (croiseur, ketch, goélette, catamaran), roues, manettes, traceur sur son bras ; le plan (`plan` : place des cadrans, du compas, des manettes, du frein) voyage dans le modèle et se lit dans `K.pb`
python3 blender/rouf.py /tmp/ro.jpg   # rouf, hublots, panneaux, bloqueurs, poulies, rail d'écoute, arceau des écrans, capote
python3 blender/pont.py /tmp/po.jpg   # filières, balcons, taquets, guindeau, ancre, enrouleur, échelle, bouée
python3 blender/cabine.py   # intérieur du croiseur et sa lumière cuite (15 min) ; `--vite` : cuisson grossière en 2 min 30, avec en plus un nom d'image : cinq rendus sans cuisson, 1 min ; `--ombre` : l'enveloppe qui arrête le soleil, 2 s. À refaire si le rouf ou le cockpit changent d'ouvertures ; puis `node scripts/ressources.mjs cabine`, `ombre`
python3 blender/moteur.py   # moteur du croiseur derrière l'échelle (5 s) ; avec un nom d'image : quatre rendus, 1 min
python3 blender/dessous.py; node scripts/ressources.mjs dessous   # quilles, safrans, embases, hélices et le bout pris dedans (20 s)
python3 blender/mat.py ketch; node scripts/ressources.mjs mat_ketch   # mât, ferrures et bômes d'un bateau (5 s), à répéter pour chacun des huit ; un nom d'image en plus : six rendus. Les cotes répètent celles de src/phys.js (z, h, y, v)
python3 blender/loin.py   # version légère de tout cela pour les vues de loin : à refaire après chaque changement du cockpit, de la barre, du rouf ou du pont
python3 blender/marins.py   # barreur et équipière (12 s) : humains Microsoft Rocketbox (licence MIT, avatars.py les télécharge), têtes et corps assemblés, vêtements reteints, gilets, cheveux ; puis `node scripts/ressources.mjs` pour equipage.glb, cheveux, skipper_couleur, skipper_matiere, equipiere_couleur, equipiere_matiere (un nom par appel ; les « matiere » prennent une minute)
python3 blender/deriveur.py; python3 blender/quillard.py /tmp/qu.jpg   # dériveur et quillard, avec les outils communs d'accastillage.py (poulies, taquets, lattes, ridoirs, moulures) ; sans nom d'image pour cuire l'ombre des creux, sinon le modèle sort sans
python3 blender/voilier.py ketch; python3 blender/voilier.py goelette   # ketch et goélette : un seul générateur, coques et plans de pont différents ; mêmes outils communs, puis node scripts/ressources.mjs ketch goelette
python3 blender/catamaran.py; node scripts/ressources.mjs catamaran   # catamaran ; avec une image, `vite` et un numéro de vue (0 à 5), un seul rendu sans cuisson, 10 s
python3 blender/imoca.py; node scripts/ressources.mjs imoca   # IMOCA ; mêmes options
python3 blender/trimaran.py; node scripts/ressources.mjs trimaran   # trimaran de course ; mêmes options
python3 blender/navires.py; node scripts/ressources.mjs navires   # les dix bateaux à moteur, chacun avec ses vitres et sa version légère (20 s) ; `python3 blender/navires.py chalutier rendu` : un seul, deux images
python3 blender/mer.py; node scripts/ressources.mjs mer   # pentes des petites vagues et écume de la mer
cd blender && python3 falaises.py   # roche des falaises, en bancs et en blocs, 48 m de côté (25 s, numpy seul)
node scripts/ressources.mjs cockpit   # puis barre, rouf, pont, loin, equipage, teck, antiderapant, cuir, toile
```

Chrome est dans `/usr/bin/google-chrome`. Le SDK Android n'est pas disponible dans la session : c'est GitHub Actions (`.github/workflows/application.yml`) qui fabrique l'APK. Suis la construction avec `gh api repos/XeIaCraft/simulateur-voile/actions/runs` (les commandes `gh pr` et GraphQL sont bloquées, utilise l'API REST).

## Livraison

- Branche de travail et pull request. Chaque push fabrique l'APK « essai » ; `main` fabrique « stable ».
- Avant de dire que c'est fini : `npm test` passe, captures regardées, construction GitHub verte.
- L'application se met à jour toute seule à l'ouverture (voir « Mises à jour »). Écris dans `src/nouveautes.txt`, en une ou deux phrases simples, ce que la personne doit regarder : elle le lit dans le jeu après la mise à jour.
- Le travail `telephone` de la construction installe l'APK sur un Android virtuel et joue les mises à jour ; ses captures sont dans l'artefact du même nom.
- Un commit qui ne touche que `docs/`, `blender/` ou des `.md` ne relance pas la construction. Les fichiers `.glb` et textures produits vont dans `ressources/`, copié dans l'app.

## Architecture

`scripts/construire.mjs` concatène les fichiers de `src/` dans une seule page, dans cet ordre, avec une **portée commune** (pas de modules). `game.js` est en dernier et démarre le jeu.

| Fichier | Rôle |
| --- | --- |
| `phys.js` | Physique pure, sans affichage : `BOATS`, `S` (état du bateau), `E` (vent, courant), `step(dt)`, relief et fonds `H(x,z)`, collisions, amarres, trafic, règles de priorité, pilotes |
| `scene.js` | Three.js 0.188 : ciel, mer (shader), coques, ponts, voiles. `buildBoat()` reconstruit tout, `updBoat(t)` anime |
| `modeles.js` | Modèles Blender de `ressources/`, cordages tressés, reflets du bateau dans le métal |
| `voiles.js` | `toile()` dessine chaque voile en mètres sur quatre plans : couleur, relief, épaisseur, coutures. `voileMat` : zigzag net de près, fronces du guindant quand la drisse est molle, plis d'écoute, lumière à travers la toile. |
| `greement.js` | Le gréement de près : `monterCables` (haubans à leur vraie grosseur, jamais sous un pixel), mâts et bômes modelés des huit bateaux (`monterMat`, `bomeModele`, `uMat(b)` : cotes venues du modèle), `voileBord` (coulisseaux, bosses de ris, sac, taud, rabans, lazy-jacks), œillets en volume, `rouleau` (voile d'avant roulée), `pointEcoute` (anneau et nœuds de chaise) |
| `equipage.js` | Barreur et équipière : squelette et gestes calculés à chaque image : `barrer()` (roue passée main sur main), winch, traversée du cockpit, rappel, regards (`viser`), visage et doigts (`vivre`), pas (`pas`), vent dans les cheveux et la veste (`vMou`). `oeil()` donne la place de la caméra du barreur |
| `terres.js` | Relief affiché : carreaux de 375 m près du bateau, panorama en secteurs au loin, texture des fonds qui suit le bateau, tout fabriqué par petites tranches (`majTerres`) |
| `world.js` | Terres, port, balises, autres bateaux, ambiances `AMB`, caméras, reflet |
| `deck.js` | Accastillage `DECK` (positions réelles), écrans en direct, postes `ST`, manœuvres `ROPES` |
| `bouts.js` | Ce qui retient chaque bout : `BT[k]` (`f` fermé, `pr` part reprise par le winch, `vit` vitesse de fuite), `tenir()`, `haul()`, `op()` pour les démonstrations, écoutes vivantes `Vifs` |
| `allege.js` | Allège les géométries dans le téléphone (meshoptimizer) pour les bateaux des ports vus de loin |
| `atelier.js` | Worker qui fabrique le monde réel : lit relief (Mapterhorn : laser à 1 m là où un pays le publie, 30 m ailleurs ; Terrain Tiles pour les fonds et en secours) et cartes (Overture, PMTiles) morceau par morceau, garde tout dans la réserve `monde-1`, rend niveaux de terrain, port, bâtiments, arbres. Sol coloré d'après les images Sentinel-2 d'EOxCloudless (`duCiel`), mêlées à la carte près du bateau ; sans elles, la carte seule. `falaises` redresse les parois là où il n'y a que le relevé à 30 m, `geologie` donne la roche de chaque région, `bois` dit où l'image montre des arbres. **Pas dans la portée commune** : glissé en texte dans la page |
| `globe.js` | Le monde réel affiché : `MR` (monde ouvert, ou `null`), `RM` (huit niveaux de terrain emboîtés, de 1,5 km à 200 km), `versLL`/`versXZ`, port et voisins, `BUD.k` qui allège la vue pour tenir le budget. `matSol` peint les parois (`FALAISES` : une ligne par roche ; matières de `blender/falaises.py`) ; `paver` coupe en quatre les carreaux d'une falaise, et une maille plus large que le relevé prend la moyenne autour d'elle |
| `souffle.js` | Le vent du relief dans le monde réel : `souffleEn(x, z)` rend la part du vent du large, la déviation et l'agitation. Le champ (96 × 96 points, 12 km) est calculé par `souffle` dans l'atelier : une couche d'air au débit conservé qui contourne et accélère, puis le sillage derrière chaque pente raide. `shelterWind` (phys.js) le lit par `MR.vent`, le nuanceur de la mer par `uSo`. L'équipier en dit un mot, jamais plus d'une fois toutes les dix minutes |
| `maree.js` | Marée harmonique, Soleil et Lune : `mareeEn(lat, lon)`, `hautMaree(m, ms)`, `etales()`. Données : `ressources/marees.bin` |
| `voyage.js` | Carte du monde pour choisir un port, départ, carte marine du lieu, prévisions Open-Meteo, sauvegarde et reprise du voyage |
| `mer.js` | La mer du monde réel : `merReelle` règle les huit vagues de `scene.js` (trois trains de houle, cinq de mer du vent) d'après les prévisions, l'abri de la côte (`expose`) et la distance au vent (`merDuVent`) ; `clarte` (eau trouble en Bretagne, claire aux tropiques), `penteMer` (le bateau accélère dans les descentes) |
| `balisage.js` | Vraies marques du monde réel `RB`, lues dans OpenStreetMap (étiquettes `seamark`) : d'abord dans la réserve du téléphone, puis dans `ressources/balises.bin` (côtes courues, faites par `scripts/balises.mjs`, sans réseau), sinon par les serveurs Overpass, carreau par carreau, gardées 45 jours : `lireMarque`, rythmes `rythmeR`, secteurs, bouées (coniques, espars, pylônes), tourelles, perches, feux, phares, clochers et tours, région B (rouge et vert échangés, `regionB`). Roches : `rocheEn` les ajoute au fond (`solR`), `poserRoches` les dessine en granit (`matGranit`), hauteur estimée d'après « couvre », « affleure » ou « sous l'eau ». Coffres : `bateauxCoffres` y met des bateaux selon la saison, `coffrePres` pour la gaffe. Sans réponse du service, pas de balise : jamais de fausse. Le service limite les demandes (429, 504) : un carreau à la fois, pauses entre deux. Essais avec une réponse imitée (`BALISES` dans `tests/carte_fictive.mjs`) |
| `large.js` | Au large : `recentrer()` ramène l'origine sous le bateau tous les 9 km, `climat()` sans réseau, `estime()` fait avancer le bateau pendant l'absence, trafic selon la distance à la terre |
| `vr.js` | Image double avec correction des lentilles, gyroscope, commandes au regard |
| `maj.js` | Écran des mises à jour, inactif hors de l'application |
| `feux.js` | Rythmes des feux `RYT` (partagés par les dessins et la mer), feux de navigation vus par secteurs, corne de brume |
| `questions.js` | Banque du permis côtier `BQ` : `q(thème, énoncé, réponses, explication, source, dessin, nombre de bonnes)`, les bonnes réponses d'abord |
| `figures.js` | Dessins du permis en SVG : `fig('b:cN')` |
| `dessins.js` | Dessins des neuf séries, mêmes règles que `figures.js` |
| `series.js` | Les neuf séries `SERIES` (338 questions) : une ligne par question, `énoncé ~ bonnes réponses d'abord ~ explication ~ source ~ dessin ~ situation` |
| `scenes.js` | Mises en situation : `situation(x, apres)` joue la question en mer. Familles `mk` (marque), `nav` (navire, `ETA`), `port`, `sem` (sémaphore), `vhf` ; marques de jour, feux du port |
| `permis.js` | Écran du permis : entraînement, examen blanc, examinateur en navigation libre, `poser()` pour une question en mer |
| `cas.js` | Cas concrets `CAS`, ajoutés à `LES` après les leçons (`pm: 1`), radio VHF |
| `carte.js` | Carte marine à plusieurs échelles (`carteSur`, partagée avec le traceur du bord ; feuilles `CGEN`, carrés de 3 km, ports), route `RT`, relèvements `REL`, jumelles `VS`, pilote sur la route |
| `bord.js` | Simulation, l'état du bord : `GRE` (équipement de chaque bateau), `BD`, électricité, moteurs et carburant, amarres (`QUAIS`), mouillage |
| `lieux.js` | Simulation, les places à bord et ce qu'on y fait : `lieuxBord`, `objetsDe(place)`, marche d'une place à l'autre, équipier, `majBord(dt)` |
| `cadrans.js` | Instruments à aiguille : `CAD` (échelles), `cadran()`, `poserAiguilles` |
| `meteo.js` | Simulation seulement : situation météo qui évolue (`SITU`, `majMeteo`), marée (`hauteurEau`), courants (`flux`), mer selon la distance à la terre (`fetchVent`), soleil et ciel selon l'heure (`ciel`), pluie, bulletin et annuaire |
| `reel.js` | Simulation, entrée et sortie : `embarquer(o)`, `quitterBord()`, tableaux `PAN` (électrique, moteur, compartiment, table à cartes), son du moteur |
| `tuto.js` | Simulation, les aides : `AI` (état), `etape()` (prochaine chose à faire, avec place et objet), `retenues()` (ce qui retient le bateau), `SOR` et `chercheSortie` (le chemin pour sortir du port), points et noms posés sur les choses, premiers gestes `TU`. Se montre et se cache : `basculerAides()` |
| `manette.js` | La manette : `MA` (état), `BM` (ordre des boutons), `majManette(dt)` lue à chaque image avant `frame`. `simM` (à bord : point de visée `#mire`, `viseM()` dit ce que ferait ✕), `ecoleM` (leçons), `menuM` (tout menu, à la croix, du bouton le plus proche au suivant), `globeM`, `surfM` (tableau électrique), page d'aide et réglage d'une manette inconnue |
| `ecran.js` | L'écran des leçons, allégé : ce qui se replie et quand (`EC`, `deplie`, `fermeL`) |
| `pied.js`, `arbres.js` | Le port à pied (pontons, passerelle, quai) et les arbres vus de près |
| `vue.js` | Simulation, la vue réelle : `VU` (regard, pied, œil), `vueReelle(dt)` (caméra), marche, doigts (`poserDoigt`, `bougerDoigt`, `leverDoigt`), `tousV()` (tout ce qu'on peut toucher), choix posés à côté de la chose, mains, ordres à l'équipier, pause, bouton retour |
| `cabine.js` | Simulation, l'intérieur du croiseur : `CAB`, descente, places, surfaces qu'on lit et qu'on touche (`PRS`), lumière du dedans |
| `embruns.js` | Gros temps : gerbes d'étrave et gouttes emportées par le vent, coup de tangage (`paquet`), `MOUIL` (pont mouillé, choc, ressort des genoux), eau qui passe le livet et court sur le passavant |
| `avaries.js` | Ce qui casse, ce qui fuit, ce qui fatigue : charge de la toile en pascals (`tenueToile`), déchirures `s.de` et ruban `s.rep`, écoute cassée `BD.av.ec`, cale (`BD.fond` en litres, `BD.fuite`, `BD.crep`), pompe à main, courroie `m.cour` et filtre `m.enc`, corps `BD.cp` (froid, sommeil, souffle), sommeil `dormir`, bouilloire |
| `homme.js` | Rester à bord : lignes de vie, gilet et longe, déséquilibre à chaque paquet de mer (`secousse`), chute retenue (`chuter`), homme à la mer (`tomber`, `equipierTombe`), vue du nageur (`oeilMer`), manœuvre de l'équipier qui revient (`manoeuvreEq`), bouée fer à cheval, échelle de bain, fin de navigation (`finMer`) |
| `peche.js` | Ce qui se prend sous la coque : casiers et filets (`semerCasiers`, tirés d'après l'endroit, donc toujours au même), hélice prise `BD.hel` (`happer`, `liberer`), algues dans le filtre `m.bou` et la prise d'eau `m.sac`, plongée en apnée (`seMouiller`, `BD.mer.ap`), image sous l'eau (`dessinerSous` : seulement la coque, `K.sous` et mon corps). Les modèles viennent de `blender/dessous.py` ; ne jamais écrire dans `.position` ou `.scale` d'une pièce clonée d'un `.glb` (elles portent sa mise à l'échelle) : la mettre dans un `THREE.Group` |
| `mature.js` | La drisse de grand-voile `BD.dri` (usure sur le réa `vieDrisse`, rupture `casserDrisse`, balancine à la place, drisse neuve `finDrisse`) et la montée au mât en chaise `BD.mat` : `asseoir`, `vieMat` (l'équipier au winch, ou moi au palan), `oeilMat` (le balancier : l'accélération du mât à ma hauteur, ce que mes mains retiennent, quand elles lâchent), `objetsMat` (ce qui se touche là-haut), `grimpeur` (mon corps), `montrerMature` (dessin). Les modèles viennent de `blender/tete.py` : têtes de mât, girouette, chaise. Le nœud de chaise est tressé dans le jeu, dans l'axe de la drisse. Au-dessus de 8 m, `allege.js` allège le pont |
| `game.js` | Leçons `LES`, conseils, interface, son, boucle |
| `page.html` | Styles et structure |

`window.voile` expose l'état pour les tests. Avec `window.__stop = 1`, la boucle est arrêtée et les tests appellent `tick`, `frame` et `draw`.

### Conventions

- Monde : x vers l'est, z vers le sud, y vers le haut, en mètres. Cap `S.psi` en radians, sens horaire depuis le nord.
- Bateau : l'étrave est vers **z négatif**, tribord vers x positif. Vitesses `S.u` (avant) et `S.v` (tribord) en m/s.
- `S.awa` et `S.twa` positifs : vent venant de tribord. `S.side` vaut 1 dans ce cas. `S.phi` positif : gîte à tribord.
- `S.cmd` et `S.helm` positifs : le bateau tourne à tribord. Une barre franche se pousse donc à l'opposé.
- Écoute : 0 choquée, 1 bordée. `s.man` : réglée par le joueur, sinon par l'équipier.
- Pas de physique : 1/120 s.

### Pièges déjà rencontrés

- `rotation.y` et le cap tournent en sens contraire : une direction (nx, nz) donne le cap `atan2(nx, -nz)` et la rotation `atan2(-nx, -nz)`. Se tromper ne se voit pas sur un ponton est-ouest, seulement en biais.
- Un commentaire en milieu de ligne avale la suite. Les commentaires vont en fin de ligne.
- Dans Blender, une face qui cite deux fois le même sommet bloque `bmesh` sans message.
- `setBoat()` recrée `S.sl`. Pour remettre le même bateau à zéro, passe par `refit()`, sinon les voiles 3D ne suivent plus les écoutes.
- Dans un shader Three.js, `#include <...>` doit commencer une ligne.
- La table à cartes et la rose des jumelles sont des `<canvas>` 2D posés sur la 3D. Une ancienne note disait que cela faisait disparaître la scène dans Chrome sans écran : ce n'est plus le cas avec la version installée ici, vérifié sur les captures.
- Le bateau tourne par rapport au soleil. N'enregistre **pas** la lumière directe du soleil dans les textures : seulement l'occlusion ambiante, les couleurs, le relief et la rugosité. Le soleil et ses ombres restent calculés en direct.
- Vent debout, la grand-voile bordée empêche d'abattre : `trims()` conseille donc de la soulager.
- Les bornes de `tests/physique.mjs` sont des garde-fous, pas des mesures. Aucune polaire n'a encore été comparée à un vrai bateau.
- L'équipage n'a pas d'animation enregistrée. `poseCrew` choisit un geste d'après la manœuvre (écoute qui travaille, virement, gîte), tout suit sa cible avec un léger retard (`am`), et la main ne colle à sa prise qu'une fois arrivée (`saisir`). `placer()` reçoit les cibles des mains et des pieds et en déduit les articulations. L'ombre, le reflet et la vue de loin dessinent une version de 1 900 triangles, rangée dans la même géométrie. `vivre()` anime le reste : yeux qui précèdent la tête, paupières, mâchoire quand ils se parlent, sourcils, chaque phalange (`SERRE` : main fermée, `serre` de 0 à 1). Les noms d'os sont dans `NOMS` de marins.py. Texture « matiere » : relief en rouge et vert, rugosité en bleu. La licence des modèles est dans `ressources/LICENCES.txt`, embarquée dans l'app.
- La clé `android/app/essai.keystore` est versionnée exprès, pour que les mises à jour s'installent par-dessus. Ne la change pas. Une publication sur le Play Store demandera une vraie clé, hors du dépôt.

## Mises à jour

- `www/version.json` (fait par `construire.mjs`) donne le numéro, l'empreinte de chaque fichier et `natif`, l'empreinte de la partie Android.
- GitHub Actions range les fichiers dans la branche `publication` (un seul commit, remplacé) et joint `maj.json` aux versions `stable` et `essai`. Le dépôt doit rester public, sinon les téléphones n'y ont pas accès.
- À l'ouverture, `MajPlugin.java` cherche une version plus récente. Même `natif` : seuls les fichiers changés sont téléchargés et la page redémarre. Autre `natif` : l'APK est téléchargé et l'installateur d'Android s'ouvre.
- Une version qui plante ou ne s'affiche pas en 90 s est retirée et la précédente revient (`Depot.java`, testé par `DepotTest.java`).
- Toucher à `android/` ou aux paquets Capacitor oblige donc la personne à confirmer une installation. Évite-le quand ce n'est pas utile.

## Permis bateau

- Les amers (`AMERS`, dans `world.js`) servent à la fois au décor, à la carte et aux relèvements : une seule position. Le clocher et la marque du quai sont sur l'axe `z = 0`, l'alignement d'entrée au 090°. `G.sansGps` cache la position partout (carte, chiffres, traceur, repères), `G.cache` cache le repère du but.
- Une leçon s'ajoute à la fin de `LES`, avant les cas du permis : la progression est gardée par numéro. `nav: 1` propose la carte, `nav: 2` ajoute les relèvements, `nav: 3` les jumelles.
- `sail` et pilote : quand la route est à moins de 54° du vent, courant compris, `suitRoute` tire des bords. Corriger le courant sans ce contrôle plante le bateau face au vent.
- Les neuf séries viennent des QCM fournis par la personne (neuf PDF sans corrigé). Les énoncés et les dessins sont refaits, les réponses et les explications sont les nôtres, tirées des textes officiels. Le site n'est pas nommé dans le jeu.
- Une situation se décrit en trois mots : `mk cE 195 n` (cardinale Est, cap 195, de nuit), `nav chal 90` (chalutier qui vient de droite), `port rrr`. `tests/permis.mjs series` vérifie que le côté dit par la réponse est celui que la mer impose, et `scenes` joue chaque situation au pilote automatique.
- Une couleur, un sens, une forme : `FORMG.sablier` (pêche) et `FORMG.bicone` (manœuvre restreinte, remorquage) se ressemblent à une erreur de signe près. Le test regarde leur taille.
- Les questions sont écrites pour ce jeu à partir des textes officiels (RIPAM et Signalisation maritime du Shom, division 240, guide des loisirs nautiques, fiche VHF). Ne recopie pas les questions d'un site de bateau-école : elles lui appartiennent. Avant d'ajouter ou de changer une règle, vérifie-la dans le texte officiel et mets la source.
- Site cité par la personne : loisirs-nautic.fr. Il refuse les visites automatiques (403), seuls ses thèmes ont servi de guide.
- L'identifiant d'une question vient de son énoncé et de son dessin : changer l'énoncé remet sa progression à zéro.
- Un cas concret suit les règles d'une leçon (`st`, `ck`, `dm`), avec `q` (la question et quand elle tombe) et `vise` (ce que la caméra regarde). Il n'est validé que si la réponse **et** la manœuvre sont bonnes. Rien à l'écran ne doit donner la réponse avant.
- Pendant une question, `tick` s'arrête sur `G.q` : la mer bouge, les bateaux attendent.

## Le monde

- `MONDE` : 20 km sur 24. `terre(x, z)` donne le relief sans les ports, `H(x, z)` avec. Dans la zone des leçons (|z| < `PRES` = 1300 et x > −1300), `H` est exactement `H0` : ne jamais y toucher, `tests/monde.mjs` le vérifie.
- La côte suit `TRAIT` (écart selon z), les îles sont dans `ILES`, les dangers dans `ROCHES`, la rivière dans `RIA`. Les ports sont dans `HAVRES` : `poser()` avance depuis le large jusqu'à la terre. Chaque port a son repère (`local`, `monde` ; u vers la terre, v vers la droite en entrant).
- Ajouter un port ajoute seul ses digues, pontons, bateaux, bouées, feux, maisons, quais (`QUAIS`), détail de carte et choix au départ. Vérifier qu'il reste sous le budget.
- Rien ne se calcule d'un coup en navigation : relief, fonds et feuilles de carte sont des générateurs avancés d'une tranche par image. `majTerres(true)` fait tout d'un coup : à appeler après un déplacement brusque (`put`), au chargement ou dans un essai.
- `TPS.k` accélère le temps (×2, ×4, ×8) quand le pilote ou l'équipier barre. `guetter()` dit ce qui ramène au temps réel.
- Le trafic de la simulation (`peupler`, `vieBord`) naît autour du bateau et ne va que là où il y a de l'eau.

## La météo et la marée

- L'eau reste à y = 0 : c'est la terre qui descend de `E.mar`. Tout maillage posé au sol va dans `FIXES` (ou `CAR`, `panoM`), tout ce qui flotte (pontons, passerelles) dans un maillage à part. Une nouvelle digue mise avec les pontons monterait avec la marée.
- `E.mar` est la hauteur au-dessus du zéro des cartes, `S.depth = E.mar - H`. Les sondes de la carte restent au zéro des cartes. Hors simulation `E.mar` vaut 0 et `E.flux` est nul : les leçons ne changent pas.
- `SITU` : chaque étape donne l'heure, le vent, la rotation, la pression, les nuages, la brume, la pluie, les rafales. Le bulletin lit la même suite. Une nouvelle situation s'ajoute là, `tests/monde.mjs meteo` vérifie qu'elle n'a pas de saut.
- `setSea(vent, force de mer)` : la mer suit le vent avec retard. Quand il tourne, la phase est reprise au bateau, sinon les vagues sautent.
- `poserAmb(a, nuit, false)` ne refait pas la photo des reflets, qui coûte cher : elle n'est refaite que si le soleil ou les nuages ont vraiment bougé.
- Marnage, courants et situations sont inventés pour ce plan d'eau imaginaire, avec des ordres de grandeur de Bretagne sud.

## Simulation en conditions réelles

Demande de la personne : « tout doit se passer comme dans la vraie vie ». C'est le mode principal (bouton « Embarquer »).

- Rien à l'écran ne conseille ni ne chiffre : on lit des aiguilles, on constate (« dur », « raide »), on écoute. `constat()` coupe les ordres dans les messages du jeu guidé. N'ajoute pas d'aide ici ; les leçons sont là pour ça.
- Chaque geste se fait à sa place, prend du temps, et peut être refusé avec la raison physique (« Le tambour ne bouge pas d'un millimètre »). Un nouvel équipement s'ajoute dans `objetsDe` : `_ob(id, nom, état visible, position, gestes)`, un geste est `[nom, secondes, effet, refus éventuel]`.
- Les leçons et la simulation partagent la physique et les bouts. Ce qui est propre à la simulation est derrière `BD.on`, et `quitterBord()` doit tout remettre en place : `tests/bord.mjs` le vérifie et joue un départ complet sur les huit bateaux.
- Les consommations, pannes et temps de chauffe sont des ordres de grandeur, pas des valeurs de constructeur.
- Une avarie a toujours une cause et un remède (`tests/avaries.mjs` les joue tous) : trop de toile dans le vent, descente ouverte dans la mer, choc à quai ou échouage, réservoir remué quand il est presque vide. Rien ne casse au hasard par petit temps. Ça s'entend et se voit d'abord ; aucun message ne donne la solution.
- Tomber dépend de la mer et de la place : `EXPO_` donne l'exposition, `secousse(f)` tire au sort à chaque paquet de mer, au plus une fois toutes les 20 s, et seulement au-dessus de f = 2,6. Mesuré sur le croiseur en 30 minutes : rien à 25 nœuds à l'étrave, 2 chutes à 32, 9 à 38, aucune à la barre. Ce sont des estimations. Longe crochée, on ne passe jamais à l'eau.
- Un corps dans l'eau suit la mer moyennée sur un mètre (`merLissee`), pas le clapot, et le plan proche de la caméra descend à 4,5 cm, sinon l'eau se troue au ras de l'œil.
- Limites de la toile : grand-voile 250 Pa, foc et génois 230, artimon 330, misaine 260, spi 105, et 1,9 fois plus pour les voiles de course. Ce sont des estimations, réglées pour que le génois entier du croiseur cède après plusieurs minutes vers 35 nœuds et jamais à 20.
- Une vague se mesure d'une image à l'autre : après un saut de position (retour dans l'application, temps accéléré), `updSpray` repart de zéro, sinon le saut passe pour un paquet de mer.

### La vue réelle

Demande de la personne : « un mode vue FPS comme dans la vraie vie, t'as pas de HUD quoi ».

- **Rien n'est posé sur l'image** : ni bouton, ni chiffre, ni repère, ni nom de place. `tests/vue.mjs` échoue si un élément apparaît. Seules exceptions, brèves : ce que je constate ou ce que l'équipier répond (`#coach`, comme un sous-titre), et les gestes possibles quand une chose touchée en a plusieurs (`#choix`). Le coin en haut à droite et le bouton retour d'Android ouvrent la pause.
- Pouce à gauche : marcher (sur les grands bateaux et au ponton). Doigt ailleurs : tourner la tête. Doigt sur une chose à portée : la prendre et la bouger (roue, manette, bout, winch). Appui bref : faire le geste, en y allant d'abord si c'est loin. Appui sur l'équipier : lui parler, puis lui montrer une chose.
- Un bout se tire par brassées : le premier sens du glissé compte, la main qui remonte ne lâche rien.
- L'œil est dans le repère du bateau (`VU.cam`), sauf au ponton où il est dans celui du quai (`VU.q`). Mon propre corps est dessiné (`debout`, `barrer`), la tête est cachée.
- Ombres et reflet se refont une image sur deux quand `BD.on` : c'est ce qui tient le budget au port.
- Sur le croiseur, la cabine est vraie (`src/cabine.js`) : capot et panneaux de descente (`BD.capot`, `BD.pann`), places du dedans (`ded: 1` dans `BD.L`), chemins par l'échelle (`cheminCab`), murs (`SOLS`). `CAB.ded` : on est dedans ; `CAB.vu` : la cabine se dessine, et l'ancien intérieur simplifié (`interieur` dans cockpit.glb) se cache.
- Le tableau électrique, la carte, le livre de bord, la VHF, le GPS, l'horloge et le baromètre y sont des surfaces dessinées dans des images (`redessine`) : un premier appui se penche dessus (`VU.surf`, `PRS`), le suivant agit. Le tableau partage ses zones avec `PAN.elec` ; ses boutons sont de vraies pièces.
- Le moteur (`moteur.glb`) n'est dessiné que si l'échelle est décrochée (`BD.ech`). Chaque pièce mobile est posée par `plan` ; `majMoteur` les fait suivre l'état de `BD.mot[0]`. Les gestes sont ceux de `PAN.cale`, partagés avec les autres bateaux.
- Lumière de la cabine : `cabine_lumiere` porte le jour en rouge, les plafonniers en vert, la lampe rouge en bleu, en racine carrée ; elle est compressée sans perte supplémentaire (sinon les parois blanches se marbrent). `cabine_reflet` est ce que les métaux reflètent. Le soleil entre pour de vrai, par la carte d'ombre : `ombre.glb` bouche les coins. `EXPO.k` est l'œil qui s'habitue.
- Dans le modèle, la première coordonnée de texture de la matière `uni` ne place pas une image : elle porte la rugosité et le métal.
- Sur les autres bateaux, et pour le moteur du croiseur, les tableaux sont encore des gros plans dessinés par-dessus la 3D, fermés en touchant à côté.

## Budget pour téléphone

Cabine du croiseur : 39 000 triangles, dessinée seulement dedans ou devant la descente ouverte. Vu d'en bas, le rouf, les leviers et les winchs détaillés se cachent, les bateaux voisins se simplifient et le reflet de la mer se refait une image sur huit : au pire 181 appels et 358 000 triangles (devant le moteur). Mesurer en alternant `frame` et `draw` une trentaine de fois : `BUD.k` met ce temps à s'adapter, et une mesure à froid donne 60 000 triangles de trop.

Depuis le permis : 122 appels et 344 000 triangles à la barre au large, 135 et 398 000 à la barre devant le port, 164 et 426 000 dans l'entrée du port (un peu au-dessus du budget, 490 000 avant). Les bateaux amarrés sont triés par distance (`placeMoored`), les rochers des digues et, depuis le pont, son propre bateau ne sont plus redessinés dans le reflet. Mesuré avec le nouveau pont, image entière (vue, ombres et reflets) : 162 appels de dessin et 383 000 triangles à la barre, 143 et 372 000 au winch, 130 et 366 000 au port. Il reste donc très peu de triangles : une nouvelle pièce doit en libérer ailleurs. Au départ du projet : 182 et 214 000 à la barre, 250 et 414 000 au port. L'équipage se dessine en un seul appel (`lotCrew`), tous les bouts du piano aussi (`cordages`), et les bateaux amarrés ont un reflet simplifié. Au-delà de 11 m, le cockpit, la barre, le rouf et le pont deviennent une seule pièce de 9 300 triangles, et les câbles des filières redeviennent des traits du jeu (`majPres`, `blender/loin.py`).

Avec les nouveaux marins : 151 appels et 379 000 triangles à la barre du croiseur, 130 et 364 000 au winch, 138 et 285 000 devant le port ; dériveur et quillard entre 50 et 100 appels, moins de 270 000 triangles.
Ketch et goélette refaits : entre 98 et 151 appels, 332 000 à 387 000 triangles. Leurs modèles comptent 72 000 et 78 000 triangles, équipage non compris.
Catamaran : 105 à 153 appels, 307 000 à 394 000 triangles (le pire : à la barre, au port). Le modèle compte 81 000 triangles, 60 000 au-delà de 15 m.
IMOCA : 92 à 135 appels, 253 000 à 335 000 triangles (le pire : à la barre, au port). Le modèle compte 62 000 triangles.

Trimaran : 97 à 137 appels, 262 000 à 356 000 triangles (le pire : à la barre, au port). Le modèle compte 57 000 triangles.

Navires de Blender : 76 à 87 appels et 200 000 à 240 000 triangles dans une situation du permis. De loin (plus de 5 longueurs et 70 m, jumelles comprises), une version légère remplace le modèle (`<nom>_loin`), elle sert aussi au reflet. Dans la marina de La Trinité, au ponton : 309 000 à 431 000 triangles et 114 à 177 appels selon la direction (411 000 au pire avant les nouvelles vedettes).
Vue réelle (ombres et reflet une image sur deux, l'image la plus lourde des deux) : au ponton 397 000 à 417 000 triangles et 170 à 180 appels, un peu au-dessus du budget ; à la barre au port 308 000 à 318 000 et 126 ; en mer sous voiles 316 000 à 396 000 et 150 à 176.

- Les formes de `blender/cockpit.py` et de `deckProf` dans `src/scene.js` (hiloire : `cote`, `haut`) doivent rester les mêmes : winchs, écoutes et taquets se posent d'après `src/scene.js`.
- Un long tube n'a de sommets qu'à ses bouts : l'ombre cuite au pied s'étale sur toute sa longueur. `bouts` dans `outils.py` ajoute une section près de chaque bout.
- Multicoque (`b.multi`) : `coqueB` donne la demi-largeur d'une coque, `halfB` celle du bateau entier, `xq` et `zq` les points d'amarrage. `solCata` dans `src/scene.js` donne la hauteur du dessus partout et doit suivre `blender/catamaran.py`. Ses petites pièces (`detail`) disparaissent au-delà de 15 m.
- Catamaran de croisière : il ne prévient pas par la gîte. `S.ch` est la part du couple de chavirage déjà utilisée, `risVoulu()` le nombre de ris d'après le vent apparent moyen. Retourné, il reste stable à l'envers.
- IMOCA (`b.quille`) : `S.qT`, `S.blT`, `S.foT` sont les réglages voulus de la quille, des ballasts (-1 sous le vent, 1 au vent) et du foil (0 à 1) ; `S.qB`, `S.blB`, `S.foB` leurs positions réelles, plus lentes. `S.qM`, `S.blM`, `S.foM` valent vrai quand la personne tient la commande, sinon `conseilCourse()` règle. `solImoca` dans `src/scene.js` doit suivre `blender/imoca.py`. On y est seul : pas d'équipière.
- Mer : huit houles calculées (physique et image), puis les petites vagues lues dans `mer_vagues`, dont la pente suit le vent (Cox et Munk). Ce que l'image ne peut plus montrer au loin est compté dans `un` : il élargit le reflet du ciel et du soleil et efface celui de la côte. `cv` est la part de surface couverte d'écume.
- Trimaran (`b.multi.tri`) : `S.leve` (0 à 1) dit combien la coque centrale est sortie de l'eau ; `assiette()` dans `src/game.js` cherche la hauteur où les trois coques portent le poids. `solTri` dans `src/scene.js` doit suivre `blender/trimaran.py`. `K.mou` : les manivelles du moulin, qui tournent quand une écoute est bordée. `S.sl[0].dep` : planté face au vent, l'équipage choque la grand-voile pour abattre.
- `b.race` : bateau de course (IMOCA et trimaran). Livrée, voiles moulées, carbone, bastaques, safrans peu freinants. `b.twin` : le catamaran seul (deux moteurs). `b.multi` : catamaran et trimaran.
- Un reflet du soleil sur une surface très lisse dépasse ce que la sonde de reflets sait stocker : elle se remplit de « pas un nombre » et toute l'image noircit. La lumière est bornée dans `opaque_fragment`, au début de `src/scene.js` ; `tests/rendu.mjs` lit la sonde de chaque bateau.
- Un bout ou une filière très fins, couchés près du pont, font une ombre en pointillés : leur couper `castShadow`.
- Dans `MAT` (`src/modeles.js`), `m` est une texture de couleur, `n` un relief, `mt` le métal, `r` la rugosité. Un nombre dans `m` arrête le rendu.
- Les formules de coque partagées par les scripts Blender sont dans `blender/coque.py`. Les mesures dont le jeu a besoin (place des bloqueurs, des écrans, du rail) voyagent dans le modèle, en propriétés lues par `userData` : ne pas les recopier dans `src/`.
- L'ombre cuite d'une petite pièce s'étale sur les grandes faces qu'elle touche et les salit. Cuire l'ombre du support sans ses pièces.
- Une paroi vue par la tranche juste derrière une autre perce en pointillés. La reculer ou l'évaser.
- Viser moins de 200 appels et 400 000 triangles par image. La VR dessine deux fois.
- Textures compressées, 2048 px au plus pour les pièces proches. APK sous 150 Mo.
- Garder la baisse automatique de définition (`pr`, `eco`).
- Postes de barre refaits : 84 à 122 appels, 186 000 à 231 000 triangles à la barre des quatre bateaux à roue.
- Un nœud de modèle porte sa propre transformation de compression : ne jamais changer sa position, le mettre dans un groupe et bouger le groupe.
- Les essais ne mesurent pas le temps réel (les machines de GitHub sont lentes) : `CAR.t` compte les points de relief calculés par image.
- La mer ne dessine que les secteurs regardés (`secteursMer`) : 27 000 triangles de moins à la barre. Simulation au port, croiseur : 175 appels et 393 000 triangles à la barre.

## Qualité visuelle

La cible est `docs/images/objectif-qualite.jpg`, rendue par `blender/winch.py`. Pour chaque modèle : un rendu Blender, puis une capture dans le jeu, comparés côte à côte. Fais les modèles toi-même par script. Si tu utilises un modèle ou une texture externe, vérifie la licence et note-la dans `docs/CREDITS.md`.
