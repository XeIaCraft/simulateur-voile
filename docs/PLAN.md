# Plan

Chaque étape se termine par une version installable et des images comparées à `images/objectif-qualite.jpg`.

## Déjà fait

- Cinq bateaux : dériveur, quillard, croiseur, ketch, goélette
- Port, balisage, coffres, haut-fond, île, courant, trafic avec priorités
- 24 leçons avec démonstrations, toutes jouées par le pilote automatique
- Postes à bord : barre, winchs, piano, étrave (complets sur les trois grands bateaux)
- VR sur téléphone, testée seulement avec des capteurs simulés
- Fabrication automatique de l'APK

## 1. Le cockpit du croiseur à la qualité du winch

- Passer `src/` en modules et à une version récente de Three.js, pour charger des modèles glTF. Les tests doivent rester verts.
- Scripts Blender dans `blender/` : winchs, hiloires, bancs et plancher en teck, roue et console, compas, piano et bloqueurs, descente, filières, rouf.
- Dépliage, puis textures : couleur, relief, rugosité et métal, occlusion ambiante. Pas de soleil enregistré.
- Export `.glb` compressé dans `ressources/`, chargement dans le jeu. Les pièces mobiles restent séparées : tambours, manivelles, roue, manette, bloqueurs, chariots.
- Garder les positions de `DECK` et les postes actuels.

Terminé quand : les vues barre, winch et piano ne laissent plus voir de forme brute, les 24 leçons passent, et le jeu reste fluide sur le téléphone.

## 2. Lumière, ciel et mer

- Ciel et éclairage plus réalistes pour chaque ambiance, reflets cohérents sur l'inox et le gelcoat
- Mer : écume, embruns, gouttes, transparence près du bord, étrave qui fend l'eau

## 3. Voiles et cordages

- Tissu avec coutures, lattes, plis et transparence. Faseyement crédible.
- Cordages tressés, tendus ou mous selon la charge, qui passent vraiment par les poulies et les chariots

## 4. Présence à bord

- Mains et avant-bras réalistes à la barre, au winch et sur les bouts
- Équipier crédible, ou absent si le résultat n'est pas bon
- Intérieur : descente, carré, table à cartes, cuisine

## 5. Les autres bateaux

- Même qualité pour le quillard, le ketch, la goélette et le dériveur
- Postes manquants : artimon, misaine, piano du quillard, tous les postes du dériveur

## 6. Comportement

- Comparer les vitesses et la gîte à des polaires publiées pour des bateaux proches, et citer les sources
- Vagues qui freinent et font enfourner, départ au lof, écoutes qui filent, vrilles et creux réglables

## 7. VR

- Réglage de l'écart des lentilles et du recentrage, essais sur le téléphone
- Manette Bluetooth
- Plus tard, version pour casque Quest, avec les mains sur la roue et la manivelle

## 8. Sons

- Winch, écoute qui file, voile qui claque, eau sur la coque, moteur, gréement dans le vent
