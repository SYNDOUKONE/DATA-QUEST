# Mobile & PWA — DATA QUEST

## Fonctionnalités

- Interface responsive mobile-first avec navigation inférieure et safe areas iOS.
- Manifest installable `/manifest.webmanifest` avec icônes PNG 192 et 512.
- Métadonnées mobile et Apple Web App dans le layout Next.js.
- Service worker `/sw.js` pour la navigation de base et les assets statiques.
- Page offline `/offline`.
- Les APIs authentifiées `/api/` ne sont jamais mises en cache par le service worker.
- Champs de formulaire avec taille de texte mobile pour éviter le zoom iOS.

## Limites

Le service worker ne synchronise pas automatiquement les completions de leçons ou les paiements. La progression et les transactions doivent être resynchronisées après reconnexion via les endpoints existants. L’installation PWA doit être validée sur un appareil mobile réel ou dans Chrome DevTools.
