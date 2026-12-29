# Plan

**L'idée, dans les mots de la personne** : l'équivalent de Microsoft Flight Simulator, mais pour la voile, et sur mobile. À côté des leçons, on est un personnage au port : on s'y promène, on prépare son bateau, et on part en mer depuis le ponton.

L'ordre ci-dessous peut changer : la chaîne « modèle Blender, textures, jeu » du cockpit sert ensuite à tout le reste.

Chaque étape se termine par une version installable et des images comparées à `images/objectif-qualite.jpg`.

## Déjà fait

- Huit bateaux : dériveur, quillard, croiseur, ketch, goélette, catamaran habitable, IMOCA, trimaran de course
- Port, balisage, coffres, haut-fond, île, courant, trafic avec priorités
- 43 leçons avec démonstrations, toutes jouées par le pilote automatique
- Bouts réels : bloqueurs, taquets, self-tailers et frein de guindeau qu'on ouvre et ferme ; un bout que rien ne retient file sous sa charge ; hale-bas et bordure changent la forme et la force de la voile ; écoutes tendues ou molles selon la charge
- Navigation : table à cartes tactile (route, sondes, symboles), relèvements aux jumelles à compas, estime, courant, alignement, feux
- Simulation en conditions réelles sur les huit bateaux : bateau froid et amarré, batteries, vannes, gazole et panne sèche, hors-bord au lanceur, amarres, housse, drisse, goupille de l'enrouleur à l'étrave, ris, changement de voile d'avant, mouillage, équipier à qui on montre un geste ; instruments à aiguille
- Postes à bord : barre, winchs, piano, étrave (complets sur les trois grands bateaux)
- VR sur téléphone, testée seulement avec des capteurs simulés
- Fabrication automatique de l'APK
- Mises à jour automatiques à l'ouverture de l'application, avec retour en arrière si une version ne démarre pas

## 0. Simulation : la suite (priorité demandée le 28 décembre 2026)

La pédagogie et les graphismes viennent après.

- ~~Carte de 20 km sur 24 : côte, îles, cinq ports avec leur balisage, dangers, phares ; temps accéléré sous pilote~~ fait
- ~~Météo qui évolue, bulletin et baromètre, marée et courants qui tournent, mer selon la distance à la côte, jour et nuit~~ fait. Reste : longue houle du large, orage, vent dévié par les reliefs
- ~~Postes de barre d'après les photos envoyées par la personne le 28 décembre 2026 (roue inox ou gainée, colonne et compas sous dôme, arceau, deux manettes et pupitre du catamaran)~~ fait
- ~~Vue réelle : première personne, aucun élément à l'écran, on touche les vraies choses (roue, manette, bouts, leviers), on marche librement à bord, l'équipier se voit et s'appelle en le touchant~~ fait. La cabine du croiseur est modélisée : on y descend par l'échelle, le tableau électrique, la carte, le livre de bord et la VHF sont de vrais objets. Derrière l'échelle, le moteur : vannes, filtres, jauge, pompe à eau, courroie. Reste : les cabines des autres bateaux ; tenir un objet en main ; le port à pied en entier
- ~~Rester à bord : ligne de vie, gilet et longe, chutes par gros temps, homme à la mer pour soi et pour l'équipier, retour au moteur, bouée, bout, échelle~~ fait. Reste : l'équipier qui revient à la voile seule, hélitreuillage et fusées, balise de détresse
- **Le monde entier** (demandé le 28 décembre 2026) : ~~relief et fonds réels, côtes, bâtiments, rues, arbres et ports réels, marée de 5 575 stations, Soleil et Lune à l'heure vraie, recentrage au large, voyage qui continue application fermée, climat de la région sans réseau, vrai vent, vraie houle, vrais courants d'Open-Meteo, couleurs du sol d'après les images satellites, vraies balises, vrais phares, roches qui découvrent, coffres avec leurs bateaux, prise de coffre à la gaffe~~ fait. Reste : balises là où OpenStreetMap en a peu (États-Unis : cartes libres de la NOAA), hauteur exacte des roches, déferlement et vagues qui tournent autour des pointes. Les leçons gardent leur plan d'eau inventé
- ~~Gros temps : embruns, paquets de mer, pont mouillé, eau dans la cale, froid, sommeil, voile déchirée, écoute cassée, courroie, filtre encrassé, avec leurs réparations~~ fait
- ~~Drisse de grand-voile qui s'use et qui casse, balancine à la place, montée au mât en chaise, à deux au winch ou seul au palan, têtes de mât modélisées~~ fait sur les six grands bateaux. Reste : l'équipier qui monte à ma place, une ampoule grillée là-haut, les drisses de foc et de spi qui s'usent elles aussi
- ~~Vraies falaises : relief au laser, roche du pays, éboulis au pied, arbres là où l'image du ciel en montre~~ fait. Reste : aiguilles et arches, qu'une carte de hauteurs ne peut pas porter (Étretat) ; bâtiments remarquables ; vagues qui déferlent sur les roches
- ~~Vent dévié par le relief : dévent, rafales qui tombent des parois, matelas d'air, accélération aux caps, visibles sur l'eau~~ fait. Reste : brises de terre et de mer (celles de la météo seulement), vent catabatique la nuit, champ plus fin que 128 m dans les calanques étroites
- ~~Ce qui se prend : casiers et filets, bout dans l'hélice à couper à la gaffe puis au couteau en plongée, algues dans le filtre à eau de mer, tour qui mord sur le winch~~ fait. Reste : algues sur la quille, dérive de l'annexe ou d'un cordage du bord dans l'hélice

## 1. Le cockpit du croiseur à la qualité du winch

- Three.js récent et chargement de modèles glTF (fait). Les tests doivent rester verts.
- Scripts Blender dans `blender/` : winchs, hiloires, bancs et plancher en teck, roue et console, compas, piano et bloqueurs, descente, filières, rouf.
- Dépliage, puis textures : couleur, relief, rugosité et métal, occlusion ambiante. Pas de soleil enregistré.
- Export `.glb` compressé dans `ressources/`, chargement dans le jeu. Les pièces mobiles restent séparées : tambours, manivelles, roue, manette, bloqueurs, chariots.
- Garder les positions de `DECK` et les postes actuels.

Terminé quand : les vues barre, winch et piano ne laissent plus voir de forme brute, les leçons passent toutes, et le jeu reste fluide sur le téléphone.

## 2. Lumière, ciel et mer

- Ciel et éclairage plus réalistes pour chaque ambiance, reflets cohérents sur l'inox et le gelcoat
- Mer : ~~embruns, gouttes~~ fait ; écume, transparence près du bord, étrave qui fend l'eau

## 3. Voiles et cordages

- Tissu avec coutures, lattes, plis et transparence. Faseyement crédible.
- Cordages tressés, tendus ou mous selon la charge (fait pour les écoutes et le hale-bas), qui passent vraiment par les poulies et les chariots (à faire : l'écoute de génois va droit au chariot, le bout qui file ne s'étale pas dans le cockpit)

## 4. Présence à bord

- Mains et avant-bras réalistes à la barre, au winch et sur les bouts
- Équipier crédible, ou absent si le résultat n'est pas bon
- ~~Intérieur : descente, carré, table à cartes, cuisine~~ fait sur le croiseur

## 5. Les bateaux

- Même qualité pour le quillard, le ketch, la goélette et le dériveur
- Postes manquants : artimon, misaine, piano du quillard, tous les postes du dériveur
- **Catamaran habitable** (fait) : deux coques, poste de barre surélevé, deux moteurs et deux manettes, réduction d'après le vent apparent, chavirage sans retour. Reste à faire : l'intérieur du carré, voir à travers les vitres, l'annexe qu'on met à l'eau, le spi ou le gennaker, l'équipier dans le cockpit du bas
- **IMOCA** (fait) : 60 pieds, course au large en solitaire, quille pivotante, foils, ballasts, mât-aile, gennaker, bastaques. Reste à faire : le J3 et le grand gennaker sur emmagasineur, le matossage des voiles, la bastaque qu'on choque et borde soi-même, dormir et pilote automatique réglable, l'intérieur
- **Trimaran de course** (fait) : 21 m, trois coques, foils courbes dans les flotteurs, mât-aile qui pivote, coque centrale qui vole, chavirage. Reste à faire : le mât qui bascule au vent, la dérive et le safran central qu'on relève, les gerbes d'eau aux étraves, l'intérieur, l'équipage au complet
- La physique connaît la stabilité à deux coques et deux moteurs. Elle connaît aussi la portance des foils, la quille pivotante et les ballasts. Elle doit encore apprendre la coque qui vole. Comparer à des polaires publiées.

## 6. Le port à pied

- Un personnage à la première personne : marcher sur les quais, les pontons et les passerelles, monter à bord et en descendre
- Choisir son bateau au ponton, à la place d'un menu
- Préparer le bateau : consulter la météo et la carte, ouvrir les vannes, vérifier moteur et batteries, ôter les housses, gréer et passer les écoutes, régler les défenses, puis larguer les amarres dans le bon ordre selon le vent
- Au retour : accoster, amarrer, ranger
- Les leçons restent accessibles directement

## 7. Comportement

- Comparer les vitesses et la gîte à des polaires publiées pour des bateaux proches, et citer les sources
- Vagues qui freinent et font enfourner, départ au lof, écoutes qui filent, vrilles et creux réglables

## 8. Manette, VR et gants

- Fait : manette PS4 (et toute manette reconnue par Android) dans tous les modes, avec point de visée, aides et réglage bouton par bouton. À essayer sur une vraie manette. En casque, seuls la barre et ✕ sont branchés : il manque les voiles et les bouts.
- Réglage de l'écart des lentilles et du recentrage, essais sur le téléphone
- **Gants faits maison à base d'ESP32**, après la manette : flexion des doigts, position du poignet (centrale inertielle), vibration. Se présenter au téléphone comme une manette Bluetooth (BLE HID) pour marcher avec le même code, puis un mode plus riche en Bluetooth LE pour la main complète. Prévoir le code de l'ESP32 et la liste des pièces dans le dépôt.
- Plus tard, version pour casque Quest, avec les mains sur la roue et la manivelle

## 9. Sons

- Winch, écoute qui file, voile qui claque, eau sur la coque, moteur, gréement dans le vent

## 10. Permis bateau

Fait : 517 questions sourcées, dont neuf séries de 338 questions corrigées et expliquées, 171 à vivre en mer (111 situations différentes) ; examen blanc, 12 cas concrets, examinateur en navigation libre, feux de nuit, marques de jour, feux de port, sémaphore, VHF, brume. Dix navires à moteur modélisés, avec vague d'étrave et sillage.

- Une vedette à moteur pilotable, pour l'épreuve pratique : démarrer, tourner au moteur seul, accoster, mouiller. Les cas se jouent aujourd'hui avec le croiseur au moteur.
- D'autres cas : ski et tractage, dépassement dans un chenal avec les signaux sonores, herbier de posidonies.
- Panneaux de port, puis la marée : hauteur d'eau, règle des douzièmes, courants qui tournent. La carte marine et la route sont faites.
