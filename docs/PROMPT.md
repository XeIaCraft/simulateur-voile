# Message de départ pour Claude Code

Dans l'app Claude, onglet **Code**, choisis le dépôt `XeIaCraft/simulateur-voile`, puis colle ce message.

```text
Lis CLAUDE.md et docs/PLAN.md, puis regarde docs/images/etat-actuel.jpg et docs/images/objectif-qualite.jpg.

Fais l'étape 1 du plan : le cockpit du croiseur à la qualité du winch de l'image objectif.

Je n'ai pas d'ordinateur, seulement mon téléphone Android. Je ne peux donc lancer aucune commande : tu fais tout toi-même, et je teste en installant l'APK de la page Releases.

Comment avancer :
1. Prépare l'environnement : npm ci, npm test, pip install bpy==5.3.1. Vérifie que tout est vert avant de changer quoi que ce soit.
2. Commence par une seule pièce de bout en bout, le winch : modèle Blender, textures, export glb, chargement dans le jeu à la place de l'actuel, manivelle et tambour animés. Envoie-moi une capture du jeu à côté du rendu Blender avant de continuer.
3. Quand cette chaîne marche, fais le reste du cockpit pièce par pièce : hiloires, bancs et plancher en teck, roue et console, piano et bloqueurs, descente, rouf, filières.
4. Après chaque pièce : npm test, captures regardées, puis commit et push sur ta branche. Vérifie que la construction GitHub est verte et dis-moi quand installer la version d'essai.

Règles :
- Le réalisme passe avant le nombre d'éléments. Une pièce ratée se refait, elle ne se cache pas.
- Garde le jeu fluide sur un téléphone : respecte le budget de CLAUDE.md et donne-moi les chiffres.
- Les 24 leçons doivent toujours passer.
- Ouvre une pull request et ne fusionne pas sans mon accord.
- Réponds-moi en français, court, avec des images. Dis-moi franchement ce qui n'est pas encore réaliste.

Prends les décisions techniques toi-même. Pose-moi une question seulement si le choix change ce que je verrai à l'écran.
```
