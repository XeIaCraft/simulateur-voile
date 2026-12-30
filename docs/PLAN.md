# Plan

**L'idée, dans les mots de la personne** : l'équivalent de Microsoft Flight Simulator, mais pour la voile, et sur mobile. À côté des leçons, on est un personnage au port : on s'y promène, on prépare son bateau, et on part en mer depuis le ponton.

Chaque étape se termine par une version installable et des images comparées à `images/objectif-qualite.jpg`.

## Déjà fait

- Huit voiliers : dériveur, quillard, croiseur, ketch, goélette, catamaran habitable, IMOCA, trimaran de course
- 43 leçons avec démonstrations, toutes jouées par le pilote automatique ; écran des leçons allégé
- Simulation en conditions réelles, à la première personne, sans rien à l'écran : armer le bateau, voiles, bouts, moteur, amarres, avaries, chute à la mer, montée au mât, bout dans l'hélice à couper sous l'eau
- Cabine et moteur du croiseur en vraie 3D
- Le monde entier : relief, fonds, ports, balises et phares réels, marée, vent, houle et courants du jour, Soleil et Lune à l'heure vraie, voyage qui continue application fermée
- Port à pied : pontons, passerelle et quai
- Tuto et aides qu'on montre ou cache ; manette PS4 dans tous les modes
- Permis côtier : 517 questions, examen blanc, 12 cas concrets, examinateur en navigation libre
- VR sur téléphone, testée seulement avec des capteurs simulés
- APK fabriquée par GitHub, essai sur un téléphone virtuel, mises à jour à l'ouverture avec retour en arrière

# Plan de développement (30 décembre 2026)

Il remplace l'ordre proposé le matin même. Douze étapes, chacune installable et jouable. Les codes renvoient à la liste complète, plus bas ; chaque point de la liste est rangé quelque part.

## Comment on avance

- **Une étape** = une grande nouveauté, un bloc de réalisme (W), un progrès visible à l'image, et la correction de ce que la personne a signalé à l'essai précédent.
- **Des versions d'essai en cours d'étape**, dès qu'un morceau se joue. La personne installe, dit ce qui ne va pas, et ça passe devant le reste.
- **Fini veut dire** : essayé par les tests, regardé en images, chiffré (images par seconde, appels de dessin, triangles, poids), source notée pour chaque valeur réelle, et honnête sur ce qui n'est pas encore juste.
- **Avant de construire**, chaque étape commence par la lecture de vraies sources : guides de voiliers, textes officiels, vidéos à bord.
- **L'ordre peut changer** : un mot de la personne suffit. Le Mac passe devant si le téléphone ne suit plus.
- Une demande de fusion par étape, jamais fusionnée sans accord. Rien ne se construit avant un « vas-y ».

## Les fondations

Invisibles à l'écran, mais sans elles plusieurs grandes idées sont impossibles. Aujourd'hui, environ un quart du code tourne sans écran (physique, marée, mer, questions) ; la vie à bord est mêlée à l'affichage.

- Z1. **Le bateau sans l'écran** : séparer ce qui se passe de ce qu'on voit. Ouvre le multijoueur, le casque relié au Mac, le retour en arrière
- Z2. **Le journal des gestes** : tout ce qui est touché et tout ce qui arrive, noté avec l'heure. Ouvre l'instructeur, le bilan, la boîte noire, le rapport d'erreur
- Z3. **La fabrique de bateaux** : un bateau décrit par une seule fiche (carène, pont, gréement, places à bord), au lieu d'un modèle écrit à la main à chaque fois. Ouvre les yachts, la flotte variée, son propre bateau
- Z4. **La fabrique de pièces** : chaque pièce a un nom, un rôle, un état, des voisines et une façon de se démonter. Ouvre l'atelier, l'établi, le bateau à retaper
- Z5. **Le corps en mouvement** : gestes enregistrés mêlés aux gestes calculés, les mêmes pour l'équipier, les passants et soi
- Z6. **Le son dans l'espace** : chaque bruit a une place, une cause et une force
- Z7. **Les paliers de qualité** : économe, normal, beau, Mac ; le jeu mesure et choisit, on peut forcer
- Z8. **Le robot marin** : chaque nuit, il part de vrais ports avec chaque bateau, navigue, mouille, revient, et signale où il est resté coincé. Répond à « je n'arrive pas à sortir du port »
- Z9. **La sauvegarde unique** : un seul fichier, daté, qu'on emporte sur un autre téléphone ou sur le Mac, et qu'une mise à jour ne casse jamais

## Les étapes

### Étape 1. Le vent dans les voiles
- Tu verras : le foc et la grand-voile se règlent comme en vrai, la toile change de forme sous tes yeux, la barre devient dure quand il y a trop de toile, et l'image monte d'un cran
- Dedans : W1, W2, W4, W5, W7, W9, W24, W26, J1, J3, X3, I5, R1, A1, A2, A3, A5, A7, A9, Z7
- Fini quand : on change un seul réglage et l'effet se voit, se sent et se mesure dans le bon sens, sur les huit bateaux ; les 43 leçons passent ; fluide sur le téléphone
- Taille : moyenne
- Risque : trop de réglages d'un coup. Réponse : l'équipier les fait tant qu'on n'y touche pas

### Étape 2. La mer qui se mérite
- Tu verras : le bateau tape, surfe, roule et peut partir au lof ; les virages et les empannages ratés coûtent ; on entend d'où vient chaque bruit
- Dedans : W3, W8, W10, W11, W12, W13, W14, J2, J4, J5, J6, I1, C1, C2, C4, N1, Y10, Z6
- Fini quand : la même vague se prend bien ou mal selon la barre ; un film du jeu à côté d'un vrai film tient la comparaison
- Taille : grosse
- Risque : le confort sur petit écran, et le coût de la mer. Réponse : mouvements d'œil réglables, mesure à chaque essai

### Étape 3. Sortir du port, et y revenir
- Tu verras : un seul accueil pour tout, des manœuvres de port justes, un mouillage où l'on dort ou pas, et plus de bateau coincé au ponton
- Dedans : B1, B2, B5, W15, W16, W17, J7, J8, J9, H1, H4, H5, H8, C6, A4, A6, A8, Y3, Z8, Z9
- Fini quand : le robot marin sort et rentre de vingt vrais ports, avec les huit bateaux, par vent de force 5
- Taille : grosse
- Risque : les places et chenaux réels manquent dans les données. Réponse : les calculer, le dire, corriger à la main les grands ports

### Étape 4. Une mer habitée
- Tu verras : des dizaines de bateaux différents qui font leur métier, dauphins, orques, oiseaux, et des gens qui bougent comme des gens
- Dedans : T1, T2, T3, T4, T5, H3, I8, U1, U2, U3, U4, U5, U6, U7, L5, W21, Z3, Z5
- Fini quand : une heure en baie sans voir deux fois le même bateau ; on reconnaît un geste sans le son
- Taille : grosse
- Risque : le budget d'images du téléphone. Réponse : modèles légers de loin, moins de monde sur mobile que sur Mac

### Étape 5. Parler, et être écouté
- Tu verras : l'équipier répond à tes ordres, un instructeur parle au bon moment et se tait le reste du temps, et tu peux revenir trente secondes en arrière
- Dedans : Q1, Q2, Q3, Q4, Q6, Q7, C7, L6, L7, W22, X4, X5, Y21, Y22, Z1, Z2
- Fini quand : une sortie complète se fait sans toucher l'écran pour les ordres, vent fort compris
- Taille : grosse
- Risque : être mal compris. Réponse : peu d'ordres au début, répétés par l'équipier avant d'agir ; l'IA libre seulement après

### Étape 6. L'atelier
- Tu verras : le moteur démonté pièce par pièce, des pannes à deviner aux signes, les mêmes en mer ensuite
- Dedans : D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D11, X2, W18, W19, C3, V3, M5, Y9, Y20, Z4
- Fini quand : une personne qui n'a jamais ouvert un moteur sait changer une turbine de pompe, dans l'ordre, et dire pourquoi
- Taille : grosse
- Risque : la justesse mécanique. Réponse : manuels d'atelier d'un vrai moteur marin, notés en source

### Étape 7. Au moteur, avec des missions
- Tu verras : semi-rigide, vedette et moto marine, la pratique du permis côtier, puis de premiers contrats
- Dedans : E1, E2, E3, E5, E6, E7, F1, B3, S6, P1, P2, P4, P6, P10, P12, M6, Y12, Y13
- Fini quand : le livret de pratique du permis se valide en entier dans le jeu ; six missions différentes
- Taille : grosse
- Risque : une coque qui déjauge n'a rien à voir avec un voilier. Réponse : sa propre physique, comparée à des essais publiés

### Étape 8. Mon bateau
- Tu verras : une épave au fond d'un chantier, démontée jusqu'à la coque puis remise à l'eau ; les intérieurs des autres bateaux ; ton bateau et ton personnage à ton goût
- Dedans : P8, D12, X6, X7, X11, X12, G1, G2, G3, G4, G5, G6, G9, G10, C5, W6, L1, L2, L3, L4, I4, I6, H9, S9
- Fini quand : chaque pièce démontée dit à quoi elle sert, et l'oublier se paie en mer
- Taille : très grosse, à livrer en morceaux
- Risque : la quantité de modèles. Réponse : la fabrique de pièces de l'étape 6, un seul bateau d'abord

### Étape 9. Le grand large
- Tu verras : le permis hauturier sur de vraies cartes, la première grande course seul autour du monde, les nuits, les quarts, les astres
- Dedans : F2, P7, M1, M2, M3, M4, M7, M8, W20, W23, V4, V8, V9, V11, B8, G7, S2, Y1, Y4, Y8, Y14, Y15
- Fini quand : le corrigé du sujet hauturier tombe juste au dixième de mille ; un tour du monde se court en temps réel, application fermée ou non
- Taille : très grosse
- Risque : les textes officiels et les cartes d'examen. Réponse : lire l'arrêté d'abord, dessiner nos propres cartes

### Étape 10. Sous la surface
- Tu verras : plonger où on veut, travailler sous la coque, épaves et faune, sécurité en surface
- Dedans : K1, K2, K3, K4, K5, P3, P5, C8, V12
- Fini quand : une plongée complète, de la préparation à la remontée, se fait dans les règles
- Taille : grosse
- Risque : les règles de décompression. Réponse : tables publiées et citées, avertissement clair

### Étape 11. Rivières et yachts
- Tu verras : écluses, péniches, ponts, courant de crue, permis eaux intérieures ; puis les yachts à moteur, avec leur passerelle
- Dedans : E4, E8, E9, F3, F4, F5, F6, H7, Q5
- Fini quand : un bief avec trois écluses se descend et se remonte ; un yacht de 24 m s'amarre avec ses propulseurs
- Taille : grosse
- Risque : un terrain tout différent de la mer. Réponse : une seule rivière, très bien faite, avant les autres

### Étape 12. Mac, PC, casque, à plusieurs
- Tu verras : le jeu en grand sur l'ordinateur, le téléphone en casque ou en instrument, et tes amis à bord
- Dedans : R2, R3, R4, R5, R6, R7, R8, X1, B9, I2, I9, N2, N3, N4, N5, Y16, Y17
- Fini quand : deux joueurs naviguent une heure sur le même bateau ; le casque ne donne pas la nausée à la personne
- Taille : très grosse
- Risque : le retard de l'image en Wi-Fi. Réponse : un essai de quelques jours sur ce seul point, avant tout le reste

### À chaque étape
- Tu verras : des ports plus vrais, des leçons et des scénarios en plus, des textes plus clairs
- Dedans : I3, I7, H2, H6, H10, B4, B6, B7, F7, F8, O1, O2, O4, O5, O7, W25, W27, Y23

### Petites choses, glissées au bon moment
- Tu verras : des plaisirs courts, qui se font vite et ne bloquent rien
- Dedans : O3, V1, V2, V5, V7, V10, Y2, Y5, Y6, Y7, Y11, Y18, Y19, T7, X17

### Plus tard
- Tu verras : ce qui demande que le reste soit solide
- Dedans : F9, G8, S1, S3, S4, S5, S7, S8, S10, P9, P11, Q8, T6, T8, V6, X8, X9, X10, X13, X14, X15, X16, X18, Y24, Y25, Y26, O6

## Si on commence par l'étape 1

1. Bâbord et tribord partout : prêt, déjà essayé sur le permis, mis de côté
2. L'écran « labo » : même bateau, même vent, un seul réglage qui bouge, l'effet en chiffres
3. Le foc : chariot, étai, drisse, penons par hauteur, chariot visible sur son rail
4. La grand-voile : chariot à la main, cunningham, chute, lattes
5. Le mât : pataras, bastaques, cintre
6. Le foc et la grand-voile qui se gênent ou s'aident
7. L'effort dans la barre : roue, vibration, regard
8. Voir l'air sur les voiles, d'un bouton
9. Le niveau « beau », et les défauts de la liste A
10. Deux leçons, les essais, les images, puis la version à installer

Une version d'essai sort après le 3, une après le 6, une à la fin.

# Liste complète

Demandée le 29 décembre 2026, complétée le 30. Les idées de la personne sont marquées ★.

## A. À régler vite

- A1. Corriger d'après l'essai d'une vraie manette PS4 ; VR à la manette : voiles et bouts
- A2. Écran couché : la marque du but passe sur une pastille ; écrans VR, jumelles et permis à mettre au style allégé
- A3. Bras hérissés quand on baisse les yeux à la barre de l'IMOCA et du trimaran
- A4. Ports serrés avec du vent (Camaret) : sortir sans rester collé au ponton, garde montante et équipier au ponton
- A5. Budget dépassé à pied dans les grands ports ; arbres qui apparaissent d'un coup
- A6. Panne d'Android vue une fois sur le téléphone virtuel, cause inconnue
- A7. Bouton « envoyer un rapport » : image, réglages, fluidité et dernières erreurs dans un seul fichier à partager
- A8. Sauvegarde qu'on exporte et qu'on reprend sur un autre téléphone
- A9. Réglage de qualité (économe, normal, beau) et mesure de fluidité sur un vrai téléphone

## B. Les modes, lissés ★

- B1. Un accueil unique avec les mêmes écrans partout : apprendre la voile, naviguer, bateaux à moteur, permis, atelier, mon bateau et moi
- B2. Un seul carnet de progression : leçons, questions, milles parcourus, manœuvres réussies, avaries réparées
- B3. Passer d'un mode à l'autre sans rupture : une question ratée ouvre la manœuvre, une manœuvre ratée ouvre la leçon
- B4. Les leçons jouées dans la vue réelle, avec les mêmes gestes que la simulation, et dans de vrais ports
- B5. Trois niveaux d'aide partout : guidé, aides à la demande, rien
- B6. Leçons manquantes : hisser et affaler, départ et arrivée au ponton à la voile, empannage de spi, gros temps, réduire en route, échouage, remorquage, navigation à deux, réglages fins
- B7. Scénarios : convoyage, sauvetage, brume, panne au mauvais moment, entrée de nuit
- B8. Régates et défis : départ, règles de course, fantôme de son meilleur parcours, polaires
- B9. **À plusieurs** ★ : en Wi-Fi dans la même pièce, ou à distance sur une partie hébergée par le PC ou le Mac d'un joueur, sans serveur à payer. Sur le même bateau (un à la barre, un aux voiles, un à la carte) ou chacun le sien. Détail en X

## C. Le son ★

Aujourd'hui les sons sont fabriqués par le téléphone : vent, eau, voile, moteur, cliquet de winch.

- C1. Son placé dans l'espace : on entend d'où vient la voile, le moteur, un autre bateau
- C2. Vrais enregistrements libres de droits, ou synthèse bien plus fine : vent dans les haubans selon la force, voile qui faseye, claque ou se gonfle, écoute qui file, poulies, bôme, bloqueurs, chaîne et guindeau
- C3. Moteurs : préchauffage, démarreur, ralenti, charge, chaque panne à son bruit ; hors-bord
- C4. Eau sur la coque selon la vitesse et l'endroit, étrave qui tape, sillage, vagues sur les rochers et la plage
- C5. Dedans : bruits étouffés, craquements, pompe de cale, vaisselle, pluie sur le pont
- C6. Port : drisses qui battent, goélands, passants, cloche, sirène, corne de brume ; ambiances selon le lieu et l'heure
- C7. Voix de l'équipier, de la VHF et du bulletin
- C8. Sous l'eau : souffle, bulles, hélice d'un bateau qui passe

## D. L'atelier : pannes et réparations ★

Déjà là : vannes, filtre à eau de mer, turbine, courroie, filtre à gazole, purge, huile, batteries, panne sèche, bout dans l'hélice, voile déchirée, écoute et drisse cassées, voie d'eau.

- D1. Trouver la panne aux signes : fumée noire, blanche ou bleue, eau à l'échappement, température, alarme, bruit, odeur, voyants
- D2. Démonter pour de vrai : outils en main, vis, colliers, joints, pièces posées, remontage dans l'ordre, erreurs qui se paient
- D3. Pannes de démarrage : batterie, cosse oxydée, coupe-batterie, démarreur, relais, préchauffage, tirette d'arrêt
- D4. Pannes de gazole : eau ou bactéries dans le réservoir, prise d'air, pompe, injecteur, réservoir encrassé
- D5. Pannes d'eau : vanne, durite, collier, échangeur, calorstat, coude d'échappement, sac plastique sur la prise d'eau
- D6. Pannes de charge et de transmission : alternateur, courroie, câble de gaz et d'inverseur, inverseur, presse-étoupe, anode, hélice
- D7. Hors-bord : bougie noyée, lanceur cassé, clavette ou goupille d'hélice, carburateur, coupe-circuit, refroidissement bouché
- D8. Entretien : vidange, heures, filtres, anodes, hivernage et remise en route ; pièces de rechange en quantité limitée
- D9. Le reste du bord : électricité, fusibles, pompes, toilettes et vannes, gaz, guindeau, pilote, propulseur ; ampoule grillée en tête de mât, drisses de foc et de spi qui s'usent
- D10. Avaries graves : barre cassée et barre de secours, hauban, démâtage, enrouleur bloqué, ancre coincée, collision, incendie
- D11. Mode atelier : la pièce sur l'établi, vue éclatée, puis la même panne en mer
- D12. Carénage : sortir le bateau, laver, antifouling, passe-coques, hélice

## E. Bateaux à moteur ★

En mer, un voilier se conduit sans permis : les permis ont surtout du sens avec ces bateaux.

- E1. Physique : déjaugeage, trim, saut de vague, virage serré, effet de pas de l'hélice, marche arrière, un ou deux moteurs, propulseur
- E2. Semi-rigide, coque ouverte à hors-bord, pêche-promenade, vedette à deux moteurs
- E3. Moto marine, avec ses règles
- E4. Bateau fluvial de location, puis péniche
- E5. Leçons : démarrer, accoster, créneau au ponton, mouiller, prendre une vague, remorquer, ski
- E6. Consommation et autonomie, plein, coupe-circuit porté au poignet
- E7. Pêche de loisir : lignes, tailles et quotas
- E8. **Yachts à moteur** ★ : vedette hollandaise à coque acier, yacht à fly de 15 m, yacht de 24 m, trawler de voyage, catamaran à moteur, grand yacht avec équipage. Deux lignes d'arbre, propulseurs d'étrave et de poupe, stabilisateurs, passerelle haute et timonerie, groupe électrogène, passerelle arrière et annexe à la grue
- E9. **Runabouts et classiques** : canot automobile en bois verni, offshore, ski nautique, coque à foils électrique

## F. Les permis ★

- F1. **Côtier** : la pratique en entier sur un bateau à moteur, avec un moniteur et le livret à valider ; plus de cas concrets (tractage, dépassement avec signaux, herbiers, port encombré)
- F2. **Hauturier** : épreuve d'1 h 30 sur carte, à refaire à l'identique : règle, compas à pointes sèches, relèvements, phares, déclinaison et déviation, dérive, courant, estime, marée par la règle des douzièmes, météo, aides électroniques, matériel de sécurité ; corrigé tracé pas à pas, puis la même route en mer
- F3. **Eaux intérieures** : 40 questions, 5 erreurs admises ; panneaux, balisage des rives, signaux sonores, montant et avalant, écluses, barrages, ponts
- F4. Un vrai terrain fluvial : canaux, écluses qui se remplissent, rivières avec du courant et des crues, ponts et tirant d'air
- F5. **Grande plaisance eaux intérieures** : formation pratique sur un grand bateau
- F6. **Certificat radio (CRR)** : examen, alphabet, vraie VHF à manipuler
- F7. Niveaux de voile, du débutant au chef de bord
- F8. Questions tenues à jour des textes, avec leur date
- F9. Examens d'autres pays, plus tard

Le détail des programmes hauturier et fluvial est à prendre dans l'arrêté du 28 septembre 2007 modifié avant d'écrire la première question.

## G. Bateaux et intérieurs ★

- G1. Catamaran : carré, cuisine, cabines des deux coques, vitres transparentes, deux moteurs à découvrir
- G2. Ketch et goélette : carré en bois, table à cartes, couchettes, cale moteur
- G3. IMOCA et trimaran : cellule de vie, siège, matossage des sacs, ballasts, moteur
- G4. Quillard et dériveur : coffres, abri d'avant, gréer et dégréer, mise à l'eau sur la cale et remorque
- G5. La vie à bord : cuisiner, gaz, eau douce, toilettes, dormir, ranger avant de partir, ce qui n'est pas rangé vole
- G6. Annexe : la gonfler, la mettre à l'eau, rames et petit moteur, la remorquer
- G7. Voiles et gréement manquants : J3, grand gennaker, spi symétrique et tangon, trinquette, artimon et misaine à leur poste, bastaques à la main, dérive et safran qui se relèvent, mât qui bascule
- G8. Autres voiliers : Optimist, dériveur solitaire, catamaran de sport, planche et foil, voilier de voyage en aluminium, vieux gréement, First 40, Mini 6.50
- G9. Usure visible : salissures, sel, voiles fatiguées, rayures, coque sale qui freine
- G10. Objets tenus en main : manivelle, gaffe, jumelles, lampe, couteau

## H. Les ports ★

- H1. Vrais chenaux et vraies places : aujourd'hui ils sont calculés, pas relevés
- H2. Les bâtiments à leur vraie forme : toits, façades, clochers, phares, remparts, enseignes ; aujourd'hui les façades sont inventées
- H3. La vie : passants, plaisanciers, pêcheurs, voitures, chariots, chiens, terrasses, lumières du soir
- H4. Capitainerie : place à demander à la VHF, bulletin affiché, horaires de marée, prix de la nuit, sanitaires
- H5. Matériel : grue, cale, aire de carénage, bornes d'eau et d'électricité, station de carburant, bouées, panneaux, échelles
- H6. Choisir son bateau en marchant sur le ponton ; monter sur les autres bateaux
- H7. Portes de bassin, écluses et seuils, ponts mobiles, quais à la bonne hauteur, passerelle qui suit la marée
- H8. Autres bateaux qui manœuvrent, ferries, pêcheurs qui rentrent ; amarrage à couple, cul à quai, pendille, corps-mort
- H9. Commerces : accastilleur, voilerie, avitaillement
- H10. Mouillages : criques, plages, descendre à terre et s'y promener

## I. Graphismes ★

- I1. Mer : vagues qui déferlent, écume qui reste, étrave qui fend l'eau, sillage en relief, transparence, reflets, vagues sur les rochers et les plages, gerbes aux étraves
- I2. Ciel : vrais nuages en volume, orage, arc-en-ciel, brume accrochée aux reliefs, étoiles et Voie lactée exactes
- I3. Lumière : soleil bas, contre-jour, éblouissement, nuit au port, phares dans la brume, gouttes sur les lunettes
- I4. Matières : bois, inox, gelcoat et cordages au niveau du winch de l'image objectif, sur les huit bateaux
- I5. Voiles : plis vivants, faseyement, spi en vrai tissu, ombre à travers la toile
- I6. Cordages : bout qui file et s'étale dans le cockpit, sacs à bouts, nœuds, lovage
- I7. Terre : arbres et maisons proches, rochers, plages, aiguilles et arches, monuments
- I8. Faune : goélands, dauphins, fous de Bassan, méduses, phoques, baleines
- I9. Moteur graphique : essai de WebGPU, textures par morceaux, détail selon la distance ; sans gain sur le téléphone, on garde l'actuel

## J. Mer, météo et physique

- J1. Vitesses et gîte comparées à des polaires publiées, sources citées
- J2. Vagues : surf, enfournement, départ au lof, vagues qui tournent autour des pointes et se creusent sur les fonds et contre le courant
- J3. Voiles, gréement, bouts, coque : la revue complète, point par point, est en W ★
- J4. Coque qui vole, foils et chavirage plus justes ; carène sale ; bateau chargé
- J5. Orages et foudre, grains, brises de terre et de mer, vent de nuit descendant, rafales plus fines dans les calanques
- J6. Marées et courants locaux : raz, bancs, barres de rivière
- J7. Échouage : béquilles, talonner, attendre, se déhaler sur une ancre
- J8. Mouillage : nature du fond, longueur de chaîne, évitage, ancre qui chasse, ancre empennelée
- J9. Amarres et pare-battages : chocs, frottements, dégâts visibles

## K. Plongée ★

Aujourd'hui on plonge en apnée sous la coque, seulement pour dégager l'hélice.

- K1. Plonger quand on veut depuis l'échelle, l'annexe ou la plage : palmes, masque, tuba, combinaison, lestage
- K2. Travaux : hélice, anodes, safran, carène à gratter, ancre coincée, passe-coque, objet perdu
- K3. Le fond : sable, roche, posidonies, algues, laminaires, poissons, épaves, couleurs qui s'éteignent, visibilité, courant
- K4. Bouteille : équilibrage, consommation, paliers, narcose, remontée ; niveaux et règles
- K5. Sécurité : pavillon, distance des bateaux, plongeur en surface, chasse sous-marine réglementée

## L. Personnages et personnalisation ★

- L1. Bateau : nom et port d'attache, couleurs de coque, pont, bandes, voiles, taud, numéro, pavillon
- L2. Équipement qui change le jeu : ancre, voiles, pilote, panneaux solaires, éolienne, électronique, radeau, annexe
- L3. Soi : visage, corps, âge, peau, cheveux, barbe, tatouages, lunettes, tenues selon le temps, bottes, gants, harnais
- L4. Équipiers à choisir, avec un caractère et des compétences ; enfants, chien
- L5. Naturel : démarche, équilibre, regard, gestes des mains, expressions, fatigue, mal de mer, froid
- L6. Mieux se comprendre : ordres à la voix, réponses de l'équipier, tâches confiées
- L7. L'équipier qui revient chercher à la voile, qui monte au mât, qui prend le quart

## M. Navigation, sécurité et vie en mer

- M1. Radar, AIS, pilote réglable, sondeur à images, GPS à alarmes ; panne d'électronique et retour au papier
- M2. Sextant et navigation aux astres
- M3. Livre de bord complet, préparation de croisière, waypoints, routage météo
- M4. Quarts, sommeil, repas, eau et vivres sur les longs voyages
- M5. Détresse : fusées, balise, radeau, hélitreuillage, remorquage, premiers secours
- M6. Équipement obligatoire selon la distance, contrôle des autorités, formalités, zones interdites, parcs marins
- M7. Ce qui dérive : conteneurs, troncs, filets, algues sur la quille
- M8. Balises et cartes là où OpenStreetMap en a peu (États-Unis : cartes libres de la NOAA), hauteur des roches

## N. Manette, VR et gants

- N1. Vibration selon l'effort ; autres manettes ; clavier et souris
- N2. Casque : écart des lentilles, recentrage, confort, toutes les commandes
- N3. Gants maison à base d'ESP32 : flexion des doigts, poignet, vibration, reconnus comme une manette Bluetooth ; code et liste des pièces dans le dépôt
- N4. Version pour casque autonome, mains sur la roue et la manivelle
- N5. Vraie barre ou vrai winch branché, si l'envie vient

## O. L'application

- O1. Fluidité, chauffe et batterie mesurées sur plusieurs téléphones ; démarrage plus rapide ; tablettes
- O2. Ports à télécharger d'avance pour jouer sans réseau
- O3. Mode photo, film et rejeu d'une manœuvre vue du dessus, pour comprendre son erreur
- O4. Textes agrandis, daltonisme, main gauche, jeu à une main, sous-titres des sons
- O5. Autres langues ; vocabulaire marin expliqué au toucher
- O6. Avant toute diffusion large : vraie clé de signature, licences affichées, confidentialité, avertissement « pas pour naviguer », fiche de magasin
- O7. Ordre dans le code : fichiers inutiles à retirer, essais du port à pied, `CLAUDE.md` à jour

# Deuxième liste (30 décembre 2026)

## P. Missions et carrière ★

- P1. **Transport** : fret à la voile (café, vin, sel), courrier, médicaments, ravitailler une île ou un phare ; arrimage, poids qui change le bateau, délai, marchandise mouillée
- P2. **Croisière** : skipper pour des clients, avec leurs envies, leur mal de mer et leur budget ; itinéraire, escales, repas, décision de rester au port
- P3. **Plongée** : amener une palanquée et assurer la sécurité en surface, inspecter une coque, retrouver un objet, épave, archéologie, filets perdus à retirer
- P4. **Secours** : remorquer, chercher quelqu'un selon un vrai quadrillage, évacuer, travailler avec l'hélicoptère, de nuit
- P5. **Science et nature** : compter les baleines, prélever du plancton, poser une bouée, équiper un animal d'une balise, ramasser du plastique, expédition polaire
- P6. **Métiers** : casiers, huîtres, pilote de port, remorqueur, taxi de rade, convoyeur
- P7. **Les grandes courses** ★, sur leur vrai parcours, avec leurs vraies règles, leur vraie classe de bateau et la météo du jour ou celle d'une année passée :
  - tour du monde : **Vendée Globe** (seul, sans escale, sans aide), **Trophée Jules-Verne** (record en équipage, départ d'Ouessant choisi sur une fenêtre météo ; à battre : 40 jours 10 h 45 min, janvier 2026), The Ocean Race (équipage, étapes), Golden Globe (à l'ancienne, au sextant)
  - Atlantique : Route du Rhum, Transat Café L'Or (l'ancienne Jacques Vabre, à deux), Mini Transat (6,50 m, sans routage), Transat anglaise, records de traversée
  - courses de quelques jours : Fastnet, Solitaire du Figaro, Tour de Bretagne, Giraglia, Sydney-Hobart, Bol d'Or
  - près du bord : Coupe de l'America, SailGP, épreuves olympiques, régate de club du mercredi soir
  - avec tout ce qui les entoure : village, ponton la veille du départ, chenal de départ, ligne, jauge, vacation radio, zone des glaces à ne pas franchir, sommeil par tranches de 20 minutes, réparation seul en mer, abandon, remontée du chenal à l'arrivée
  - les noms et logos de ces courses sont protégés : parcours et règles d'abord, noms officiels seulement avec un accord si le jeu est diffusé
- P8. **Un bateau à retaper** ★, pour comprendre à quoi sert chaque chose et comment c'est fait :
  - le trouver au fond d'un chantier, le visiter avec un expert, sonder la coque au marteau, estimer le travail et le prix
  - démonter en couches : gréement, accastillage, pont, aménagements, moteur, électricité, plomberie, quille et boulons, safran et mèche, jusqu'à la coque nue
  - chaque pièce prise en main dit son nom, son rôle, ce qui la relie aux autres, et ce qui se passe en mer si elle manque
  - les métiers : stratifier, poncer, traiter l'osmose, peindre, recoller un pont, refaire un joint de hublot, sertir un hauban, coudre une voile, câbler un tableau, aligner un arbre d'hélice
  - se tromper compte : un collier oublié ou un hauban mal serré se retrouve en mer, des semaines plus tard
  - mise à l'eau, mâtage, réglage du gréement à quai, premiers essais, puis la croisière qu'on préparait
- P9. **Devenir moniteur** : enseigner à des débutants qui font de vraies erreurs
- P10. **Carrière au choix** : réputation, contrats, argent, brevets exigés comme dans la vie ; ou tout ouvert, sans carrière
- P11. **Routes de légende** : tours du monde célèbres, route des épices, grands voiliers, avec les bateaux et les instruments de l'époque
- P12. Missions fabriquées d'après le vrai port, la vraie météo et le vrai jour

## Q. Parler au jeu ★

- Q1. **Ordres à l'équipier** : « Paré à virer », « Borde le génois », « Prends la barre, cap 240 ». Il répète, répond, fait, et comprend mal si le vent hurle. Une reconnaissance vocale française libre pèse environ 41 Mo et marche sans réseau
- Q2. **Instructeur à bord** : il regarde ce qu'on fait, parle au bon moment, montre le geste, pose des questions, se tait quand tout va bien ; plusieurs caractères
- Q3. **Questions libres** : « pourquoi ça faseye ? », « c'est quoi, ce feu ? » en le regardant. Il répond d'après l'état réel du bateau
- Q4. **Bilan de sortie** : la trace, les erreurs, les progrès, l'exercice suivant
- Q5. **Parler aux autres** : CROSS, capitainerie, éclusier et autres bateaux à la VHF, gens du port ; épreuve orale du certificat radio
- Q6. **IA embarquée, par paliers** : d'abord des ordres reconnus et des réponses écrites d'avance (léger, sûr) ; puis un petit modèle qui comprend les phrases libres (environ 300 Mo) ; puis une vraie conversation (environ 3 Go, téléphone récent ou Mac), à télécharger seulement si on veut
- Q7. **Garde-fous** : sur la sécurité et les permis, l'IA répond seulement d'après les textes du jeu et dit quand elle ne sait pas ; micro ouvert seulement quand on appuie ; rien ne sort de l'appareil
- Q8. Anglais maritime, pour s'entraîner à la radio à l'étranger ; sous-titres

## R. Mobile, Mac et casque ★

- R1. **Un cran de plus sur mobile dès maintenant** : niveau « beau » avec plus de détail, qui redescend seul si l'image ralentit
- R2. **Version Mac** : même jeu, même sauvegarde, mêmes voyages ; clavier, souris, manette, grand écran
- R3. **Deux niveaux de monde** : léger sur mobile ; sur Mac, nuages en volume, mer plus fine, reflets, foule, végétation, textures et ombres plus poussées, vue plus lointaine
- R4. **Téléphone en casque** : le Mac calcule les deux yeux, le téléphone affiche et renvoie les mouvements de la tête par le Wi-Fi. Difficulté : au-delà d'environ 15 ms de retard, on a la nausée. Le téléphone devra recaler l'image lui-même entre deux envois
- R5. **Téléphone en instrument** quand on joue sur le Mac : carte, VHF tenue en main, compas de relèvement, manivelle de winch qu'on tourne pour de vrai
- R6. **À plusieurs, partie hébergée chez soi** ★ : le Mac ou le PC tient la mer et la météo, les téléphones s'y connectent ; l'un barre, l'autre est équipier
- R8. **Version PC** (Windows, Linux) en même temps que le Mac : le jeu est déjà fait de technologies web
- R7. Téléviseur, plusieurs écrans, casque autonome

## S. Nouveaux bateaux ★

- S1. **Sport et foil** : 49er, catamaran de sport, planche, wingfoil, kitefoil, monotype volant
- S2. **Course** : Mini 6.50, Class40, Figaro, trimaran géant, bateau de la Coupe de l'America
- S3. **Voyage** : dériveur en aluminium, voilier polaire, petit voilier transportable, cotre ancien
- S4. **Travail à la voile** : voilier-cargo moderne, thonier, langoustier, trois-mâts
- S5. **Du monde entier** : pirogue à balancier, jonque, boutre, felouque, sinagot, voile latine, voile au tiers
- S6. **Moteur et métiers** (les yachts sont en E8) : canot de sauvetage, remorqueur, pilotine, chalutier, vedette de plongée, bac, bateau électrique, péniche
- S7. **À la rame et à la pagaie** : annexe, aviron de mer, kayak, paddle
- S8. **Handivoile** : bateaux adaptés et commandes adaptées
- S9. **Son propre bateau** : partir d'une longueur, d'une carène et d'un gréement, ou recopier le bateau qu'on a en vrai
- S10. Drone volant pour filmer, robot sous-marin pour regarder dessous

## T. La vie ★

- T1. **Orques** : rencontres au large de Gibraltar, du Portugal et de la Galice, qui s'intéressent au safran. Les entendre, les voir, sentir les coups dans la barre, perdre un bout de safran, rentrer avec une barre de fortune. Les conseils publiés se contredisent (s'arrêter, ou rejoindre l'eau peu profonde) : prendre le texte officiel avant d'écrire la leçon. Ailleurs, elles passent sans toucher au bateau
- T2. **En mer** : dauphins à l'étrave, baleines et leur souffle, risque de collision, tortues, phoques, requins, raies, thons sous les oiseaux, poissons volants sur le pont, méduses, mer qui brille la nuit
- T3. **Dans l'air** : goélands voleurs, fous qui plongent, albatros au sud, oiseau fatigué qui se pose à bord
- T4. **Le trafic** ★ : **beaucoup de modèles différents, chacun dans plusieurs versions** (taille, couleur, usure, pavillon, équipage, chargement), pour ne jamais voir deux fois le même bateau. Porte-conteneurs, vraquier, pétrolier, méthanier, roulier, paquebot, ferry, câblier, drague, chalutier, fileyeur, caseyeur, bolincheur, thonier, remorqueur, pilotine, vedette de sauvetage, de gendarmerie et de douane, navire de guerre, sous-marin en surface, voiliers de tout âge, vieux gréements, trois-mâts-école, yachts, vedettes, pêche-promenade, semi-rigides, motos marines, kayaks, planches, paddles, école de voile, baigneurs, plongeurs, hélicoptères, avions, éoliennes en mer. Chacun fait son métier : il pêche, il livre, il régate, il mouille, il rentre à l'heure
- T5. **Le port qui vit** : horaires, ouverture des commerces, marché, criée, enfants, voisins de ponton qui prennent les amarres et discutent
- T6. **Le calendrier** : vraies fêtes, feux d'artifice, régates connues, grandes marées, saisons, neige, glace, mousson, saison des cyclones
- T7. **Le ciel rare** : rayon vert, arc-en-ciel, trombe, aurores, étoiles filantes, éclipses à leur vraie date, station spatiale
- T8. **Chacun sa vie** : des personnages qu'on recroise de port en port et qui se souviennent

## U. Des gestes naturels ★

- U1. De vrais mouvements enregistrés, libres de droits, mêlés aux gestes calculés
- U2. L'équilibre : se tenir, plier les genoux, compenser la gîte et la vague, s'agripper, glisser
- U3. Les mains : chaque objet pris comme il faut, bout qui passe de main en main, gestes à deux
- U4. Les petits riens : boire, remettre sa capuche, regarder le plan de voilure, s'asseoir, bâiller, rire
- U5. Lèvres accordées à la voix, regard qui suit celui qui parle, expressions
- U6. Vêtements et cheveux qui bougent dans le vent
- U7. Son propre corps quand on baisse les yeux : jambes, pieds, ombre

## V. Autres idées

- V1. **Répéter sa vraie sortie** : son port, la météo annoncée pour demain, l'heure du départ, pour s'entraîner avant d'y aller. Jamais pour naviguer pour de vrai
- V2. **Suivre son voyage sans ouvrir le jeu** : où est le bateau en ce moment, alarme si le vent tourne ou si l'ancre chasse
- V3. **Matelotage** : nœuds faits avec les doigts, épissure, couture de voile, réparation de fortune
- V4. **Lire le ciel** : prévoir le temps aux nuages et au baromètre, puis comparer avec ce qui arrive
- V5. **Album de voyage** : photos, trace, journal, carte postale à envoyer
- V6. **Bouteilles à la mer** : messages d'autres joueurs, bateaux fantômes de ses amis, livre d'or des ports
- V7. **Mode calme** : naviguer sans but, cinq minutes, avec seulement le vent et l'eau
- V8. **Naviguer à l'ancienne** : sans électronique, au plomb de sonde, au loch à bateau et au sextant
- V9. **Le corps** : mal de mer, froid, soleil, faim, moral, et ce qu'on fait contre
- V10. **Révision du jour** : trois questions de permis ou un feu à reconnaître
- V11. **Météo extrême, pour apprendre à l'éviter** : cyclone à contourner, route météo, décision de ne pas partir
- V12. **Enseigner l'écologie** : mouiller hors des herbiers, eaux noires, distance des animaux, zones protégées

# Troisième liste (30 décembre 2026)

## W. Le réalisme, système par système ★

Demandé avec le foc comme exemple : « on peut un peu tout faire plus réaliste ». Pour chaque système : ce que le jeu fait vraiment aujourd'hui, relevé dans le code, puis ce qu'il faut.

**Voiles et gréement**

- W1. **Voile d'avant.** Aujourd'hui : l'écoute, et c'est tout ; les penons du haut et du bas disent la même chose. Il faut : chariot sur son rail avec son piston, drisse, tension d'étai, barber, rouler en gardant la forme, foc qui touche les barres de flèche si on borde trop, chute qui bat et nerf de chute, penons de chaque hauteur qui parlent séparément, changement de foc à l'étrave
- W2. **Grand-voile.** Aujourd'hui : écoute, bordure, hale-bas, drisse, ris ; le chariot se place tout seul. Il faut : chariot à la main, cunningham, nerf de chute, lattes et leur tension, penons de chute, balancine qu'on oublie, bôme trop basse, ris mal pris qui déchire la toile
- W3. **Spi et gennaker.** Aujourd'hui : asymétrique, envoyé avec sa chaussette et ses gestes. Il faut : spi symétrique, tangon, bras, écoute, hale-bas et balancine de tangon, empannage du tangon, spi en cocotier, dans l'eau ou en chalut, bras lâché, départ au tas, tenue à la main
- W4. **Mât et gréement.** Aujourd'hui : le mât est raide et rien ne se règle. Il faut : pataras, bastaques et ridoirs, quête, cintre qui aplatit la grand-voile, étai qui fléchit, haubans sous le vent qui mollissent, vibrations, réglage à quai puis vérifié au près
- W5. **Les voiles entre elles.** Aujourd'hui : chacune travaille seule, avec la même courbe pour toutes. Il faut : le foc qui guide l'air sur la grand-voile, la grand-voile qui gêne quand elle est trop bordée, le foc masqué au vent arrière puis en ciseaux, une courbe par type de voile, le haut qui a plus de vent que le bas
- W6. **Voiles qui vieillissent** : tissu ou membrane, creux qui recule avec les milles, coutures, mouillées et lourdes, raidies par le sel
- W7. **Winchs et bouts.** Aujourd'hui : deux vitesses, charge en décanewtons, bloqueurs, surpattage, bouts qui filent. Il faut : nombre de tours sur la poupée (un pour ravaler, trois ou quatre pour tenir), bout qui brûle les mains, frottement de chaque renvoi, élasticité, usure au ragage, poulie qui casse, palan à compter ses brins, bouts emmêlés s'ils ne sont pas lovés
- W8. **Virer et empanner.** Aujourd'hui : le foc change de côté sans gêne, la bôme claque sans rien casser ni blesser. Il faut : foc qui frotte sur le mât et s'accroche, moment juste pour larguer, embraquage avant que la voile se charge, relance ; empannage qui peut casser la bôme, arracher le vit-de-mulet ou frapper quelqu'un, frein et retenue de bôme

**Mer et coque**

- W9. **La barre.** Aujourd'hui : le bateau lofe à la gîte, mais on ne le sent pas dans la main. Il faut : effort dans la roue, la manette et l'image, barre qui devient dure quand il y a trop de toile, safran qui décroche ou sort de l'eau, départ au lof
- W10. **La coque dans les vagues.** Aujourd'hui : le bateau suit la surface, les vagues le ralentissent d'une quantité moyenne et le poussent dans la descente seulement dans le monde réel. Il faut, vague par vague : tangage vrai, étrave qui tape et arrête le bateau, surf qui se gagne à la barre, enfournement, roulis au vent arrière, cap qui se tord au passage de la crête, intérêt de lofer dans la vague
- W11. **La mer elle-même.** Aujourd'hui : plusieurs houles additionnées. Il faut : vraie mer du vent qui met des heures à se lever et à tomber, vagues qui se creusent sur les fonds et contre le courant, qui tournent derrière une pointe, qui déferlent et couchent un bateau, clapot renvoyé par une digue, sillage des ferries
- W12. **Le vent.** Aujourd'hui : vent du jour, rafales, dévent du relief. Il faut : bascules à exploiter, veines et risées qui se propagent en éventail, vent masqué par les autres bateaux, les cargos et les bâtiments du port, brise qui s'installe, front qui passe avec sa rotation, ligne de grain qu'on voit venir
- W13. **Le poids.** Aujourd'hui : l'équipage se place tout seul. Il faut : se mettre au rappel, avancer ou reculer, matosser les sacs, gazole, eau et vivres qui pèsent, bateau trop chargé, eau dans les fonds qui se balance
- W14. **Marche arrière, dérive, inertie** : reculer à la voile, dériveur qui glisse de côté dérive relevée, erre de 12 tonnes qui ne s'arrête pas

**Port et mouillage**

- W15. **Manœuvres de port** : pas de l'hélice et souffle sur le safran selon le moteur, propulseur d'étrave, vent qui prend l'étrave, amarre passée en double, garde pour pivoter, pare-battage qui roule ou manque, équipier qui saute trop tôt, rayure et facture
- W16. **Mouillage.** Aujourd'hui : l'ancre tient selon la longueur de chaîne et peut déraper. Il faut : vase, sable, roche, herbe, chacun sa tenue ; ancre qui laboure avant de crocher, contrôle au moteur, évitage avec les voisins, main de fer, bouée d'orin, ancre coincée, alarme, quart de mouillage, houle qui tourne la nuit
- W17. **Échouage et chocs** : fonds qui changent tout, coup de talon sur la quille et ses boulons, gîter pour se dégager, attendre la marée, choc qui laisse une vraie trace

**À bord**

- W18. **Moteur.** Aujourd'hui : préchauffage, démarrage, température, pannes principales. Il faut : charge selon le pas d'hélice et la mer, inverseur qu'on ne passe pas à plein régime, moteur qui cale, bulles dans le gazole à la gîte, bruit et vibration à chaque régime
- W19. **Énergie, eau, gaz.** Aujourd'hui : batteries, disjoncteurs, consommation. Il faut : vraie courbe de charge, alternateur, panneau solaire et hydrogénérateur, quai, eau douce comptée, chauffe-eau, gaz qui s'accumule dans les fonds, toilettes et vannes, condensation
- W20. **Naviguer.** Aujourd'hui : compas, carte, relèvements, GPS, marée et courants. Il faut : déclinaison et déviation du compas, erreurs du loch, sondeur et GPS qui se trompent, cartes papier du lieu avec leurs vraies sondes, instructions nautiques, journal tenu à la main
- W21. **Règles et feux** : chaque bateau rencontré applique les vraies règles, se trompe parfois, répond à la VHF, montre les bons feux et les bonnes marques
- W22. **L'équipier.** Aujourd'hui : il exécute, il revient chercher un homme à la mer. Il faut : il a besoin de temps, il se trompe, il se fatigue, il a peur ou froid, il annonce ce qu'il fait, il sait plus ou moins selon son niveau
- W23. **Le corps.** Aujourd'hui : force, froid et fatigue. Il faut : équilibre à perdre, mal de mer, brûlure aux mains, soleil, faim, blessure à soigner, nuit où l'œil met vingt minutes à voir
- W24. **Parler comme à bord** ★ : bâbord et tribord partout, à la place de gauche et droite, comme au permis ; amure, au vent et sous le vent, border et choquer, lofer et abattre ; ordres dans leur vraie forme et réponse de l'équipage (« Paré à virer ? », « Paré ! »). La définition de bâbord est donnée une seule fois, au début

**Être sûr que c'est juste**

- W25. Chaque réglage comparé à des guides de voiliers, des polaires publiées et des vidéos à bord ; source notée à côté du chiffre
- W26. Un écran « labo » caché : même bateau, même vent, on change un seul réglage et on lit l'effet sur la vitesse, la gîte et la barre
- W27. Faire essayer par de vrais marins et un moniteur, noter ce qu'ils disent, corriger

**Ce que font les autres simulateurs**, pour ne pas se tromper de cible : eSail, le plus cité pour la justesse, enseigne la vrille et le creux des voiles, le mouillage, l'amarrage et l'homme à la mer, avec chariot de grand-voile, hale-bas et winchs manœuvrés ; son mode en direct fait passer dépressions et anticyclones. Sailaway mise sur la météo réelle et les grandes traversées. 2Sail fait régler forme de voile, vrille, ris et dérive. Je n'ai pas trouvé de simulateur grand public qui annonce la flexion de l'étai ou le vent masqué par les autres bateaux : ce sont deux places à prendre, avec le port à pied, l'atelier et la vie à bord.

## X. Encore des idées

- X1. **Partie à plusieurs, en détail** ★ : invitation par code ou QR code ; voix entre joueurs comme à la VHF, avec sa portée ; un moniteur qui prend la barre ou provoque une panne sur le bateau de l'élève ; régate entre amis ; flottille en croisière ; remorquer ou dépanner un autre joueur ; course en différé quand on ne joue pas à la même heure
- X2. **L'établi à nœuds et à pièces** : tourner dans la main chaque pièce du bateau, la voir en coupe, la voir travailler au ralenti (winch, bloqueur, enrouleur, inverseur, pompe, presse-étoupe)
- X3. **Regarder l'invisible** : montrer l'air sur les voiles, l'eau sur la quille, les forces dans les bouts, le courant. Un bouton, puis tout redisparaît
- X4. **Et si ?** : revenir trente secondes en arrière et refaire le geste autrement ; comparer les deux traces
- X5. **La boîte noire** : après un accident, on rejoue la chaîne des petites erreurs qui y a mené
- X6. **Chantier naval** : construire son bateau, du plan à la mise à l'eau : bois, contreplaqué, polyester, aluminium
- X7. **Voilerie et gréement** : couper une voile, choisir sa forme, la voir travailler, la retoucher
- X8. **Jouer d'autres rôles** : moniteur, sauveteur, pilote de port, éclusier, CROSS, capitaine de cargo qui voit arriver le petit voilier
- X9. **Naufrages et sauvetages célèbres**, à revivre pour comprendre, avec respect et sources
- X10. **Phares et sémaphores** : les visiter, les allumer, comprendre leur rythme
- X11. **Les saisons du bateau** : hivernage, carénage de printemps, assurance, contrôle, place de port, budget de l'année
- X12. **Occasion et location** : visiter, essayer, négocier, état des lieux, caution
- X13. **Enfants** : Optimist, chasse au trésor, vocabulaire en jeu, bateau qui pardonne
- X14. **Entraînement pour de vrai** : fiche de sortie à emporter, liste avant départ, exercices à refaire sur l'eau, simulation de son propre port avec sa place
- X15. **Relier un vrai bateau** : lire les données d'une vraie sortie (trace GPS, vent, cap) et la rejouer dans le jeu
- X16. **Écrire ses propres scénarios** et les partager : lieu, bateau, vent, panne, consigne
- X17. **Radio de bord et ambiances** : musique, bulletin, silence ; veillée au mouillage
- X18. **Le temps qui passe** : naviguer en 1900, 1960 ou aujourd'hui, avec les bateaux, les ports et les instruments de l'époque

# Quatrième liste (30 décembre 2026)

## Y. D'autres idées

**Naviguer autrement**

- Y1. **N'importe quel jour depuis 1940** : les archives météo libres donnent le vent heure par heure. Revivre une tempête, une course passée, ou le jour de sa naissance dans son port. Maille d'environ 25 km : assez au large, à affiner près des côtes
- Y2. **L'œil du marin** : deviner la force du vent, une distance, une vitesse, un cap, la route d'un autre bateau. Le jeu montre la vérité et l'œil progresse
- Y3. **Cherche l'erreur** : avant de partir, un bateau préparé par quelqu'un d'autre avec dix défauts cachés : manille ouverte, vanne fermée, goupille absente, écoute mal passée. Ceux qu'on rate se retrouvent en mer
- Y4. **Partir ou pas ?** : un bateau, un équipage, un bulletin. On décide, puis on voit ce que la vraie journée a donné. Rester au port peut être la bonne réponse
- Y5. **Les yeux fermés** : barrer au son, à la vibration et à la voix. Un exercice pour tous, et un mode complet pour les personnes aveugles
- Y6. **La manœuvre du jour** : même port, même vent, même bateau pour tout le monde, trois minutes
- Y7. **Écran éteint** : téléphone dans la poche, on entend le bateau vivre ; l'équipier appelle quand il faut décider
- Y8. **Les grands passages** : raz de Sein, raz Blanchard, golfe du Morbihan, Gibraltar, cap Horn, Magellan, Panama, Corinthe, Nord-Ouest. Chacun avec sa difficulté et sa bonne heure
- Y9. **Stage de survie** : gilet qui se gonfle, radeau à percuter et à retourner, fusées, balise, groupe serré dans l'eau, treuillage ; en piscine, puis en mer
- Y10. **Gros temps, les vraies techniques** : tourmentin, grand-voile de cape, fuite, traînards, ancre flottante, cape courante. Chaque bateau réagit à sa façon
- Y11. **Voile radiocommandée** : un petit bateau d'un mètre dans le bassin du port. On voit les réglages de l'extérieur, et on régate en cinq minutes
- Y12. **Baptême de mer** : emmener quelqu'un qui n'a jamais navigué. Le but : qu'il veuille revenir
- Y13. **Le briefing** : l'équipage fait en mer ce qu'on lui a expliqué au port, et rien de ce qu'on a oublié de dire
- Y14. **Les vrais rapports d'accident** : le Bureau d'enquêtes sur les événements de mer publie ses enquêtes avec leurs enseignements. En faire des situations à rejouer, avec la source, sans les noms, dans le respect des victimes
- Y15. **La météo comme au large** : Navtex, carte reçue par radio, fichier de vent téléchargé lentement par satellite, qui coûte et qui se trompe

**Toucher pour de vrai**

- Y16. **Le vent sur le visage** : un ventilateur commandé par une ESP32, qui souffle du bon côté et plus fort dans les rafales. Complète les gants et le casque
- Y17. **Commandes à imprimer en 3D** : manivelle de winch, barre franche, taquet et poignée de gaz, avec leur ESP32 ; plans dans le dépôt
- Y18. **Barrer en inclinant le téléphone**, tenu comme une barre franche
- Y19. **Maquette sur la table** : son bateau en réalité augmentée, qu'on ouvre couche par couche. À vérifier : ce que l'application Android permet

**Apprendre mieux**

- Y20. **Le nom sous le doigt** : toucher une pièce donne son nom et son rôle ; puis l'inverse, « montre-moi le vit-de-mulet »
- Y21. **Le carnet d'erreurs** : le jeu retient ce qu'on rate et le remet devant nous, plus tard, dans une vraie situation
- Y22. **Le fantôme du skipper** : la même manœuvre faite par un bon marin, en transparence sur la sienne
- Y23. **D'où ça vient ?** : chaque chiffre et chaque règle du jeu montre sa source, ou dit « estimation »
- Y24. **Bac à sable de la stabilité** : déplacer le lest, l'équipage ou de l'eau dans les fonds, et voir quand le bateau ne revient plus

**Le monde**

- Y25. **Les vrais navires, en direct** : cargos et ferries à leur vraie place, d'après les signaux AIS. Il existe un service gratuit, mais il refuse les connexions directes d'une application : il faudra un relais, par exemple le Mac ou le PC de la personne
- Y26. **Les nuits rares** : feu de Saint-Elme en tête de mât, vaisseau fantôme au loin, glaces qui craquent. Presque jamais, pour qu'on en parle

## Règles qui ne bougent pas

- Le réalisme passe avant le nombre d'éléments. Une pièce ratée se refait.
- Moins de 200 appels de dessin et de 400 000 triangles par image sur mobile, tant que R1 n'a pas été mesuré sur le téléphone.
- Les leçons passent toutes, et chaque nouveauté a son essai.
