# Simulateur de voile

Simulateur de voile 3D en français pour apprendre à naviguer, sur téléphone Android et en VR.

![État actuel](docs/images/etat-actuel.jpg)

## Installer sur le téléphone

1. Ouvre la page **Releases** de ce dépôt (dans Chrome, connecté à GitHub).
2. **Version stable** : la branche principale. **Version d'essai** : le travail en cours.
3. Touche `simulateur-voile.apk`, puis ouvre le fichier. Android demande une fois d'autoriser les installations depuis Chrome.
4. Ensuite, plus rien à faire : l'application se met à jour toute seule à l'ouverture, sans perdre la progression. Touche la ligne « Version » de l'accueil pour choisir entre versions stables et essais.

L'application est fabriquée automatiquement par GitHub à chaque modification, en quelques minutes.

## Faire avancer le projet

Tout se fait depuis l'onglet **Code** de l'app Claude. Le message de départ est dans [docs/PROMPT.md](docs/PROMPT.md), les étapes dans [docs/PLAN.md](docs/PLAN.md).

## Contenu

- `src/` : physique, rendu, port, accastillage, VR, leçons
- `blender/` : modèles 3D fabriqués par script
- `android/` : application
- `tests/` : vitesses des bateaux et 43 leçons jouées par le pilote automatique, bloqueurs et taquets
