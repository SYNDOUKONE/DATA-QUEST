# Installation sur téléphone — DATA QUEST

DATA QUEST est une application web progressive (PWA) avec un manifest, des icônes et un service worker. Elle peut être ajoutée à l’écran d’accueil d’un téléphone.

## Prérequis

- Le frontend doit être déployé avec une adresse **HTTPS** accessible depuis le téléphone.
- Le backend et l’API doivent être joignables depuis ce déploiement.
- Ne pas exposer le sandbox, une base de données ou un service d’administration publiquement. Ne pas utiliser de tunnel ou de reverse proxy public pour contourner cette règle.

La page `/install` contient les mêmes instructions dans l’application.

## Android avec Chrome

1. Ouvrir l’URL HTTPS de DATA QUEST dans Chrome.
2. Ouvrir le menu `⋮` en haut à droite.
3. Choisir **Installer l’application** ou **Ajouter à l’écran d’accueil**.
4. Confirmer. L’icône DATA QUEST apparaît dans la liste des applications.

## iPhone avec Safari

1. Ouvrir l’URL HTTPS de DATA QUEST dans Safari.
2. Toucher le bouton **Partager** en bas de l’écran.
3. Choisir **Sur l’écran d’accueil**.
4. Toucher **Ajouter**.

Sur iOS, Safari est généralement nécessaire pour l’installation d’une PWA. Chrome sur iOS peut ne pas proposer le même bouton.

## Utilisation et limites

- L’application se lance en mode standalone depuis l’écran d’accueil.
- Le service worker met en cache la navigation de base et la page offline, jamais les APIs authentifiées `/api/`.
- Les completions de leçons, les payments et les quotas IA doivent être resynchronisés après reconnexion.
- QUESTY utilise automatiquement la clé Mistral configurée côté serveur ; aucun utilisateur n’a à ressaisir une clé, et chaque client conserve son propre quota.
- Tester l’installation sur un appareil réel ou dans les outils de développement mobile de Chrome avant la mise en production.
