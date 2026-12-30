# Guide de développement

## Convention

- Travailler par phase et livrer des fonctionnalités testées.
- Ne pas modifier les fichiers générés à la main.
- Stage uniquement les fichiers du changement avec `git add -- <chemin>`.
- Ne jamais committer `.env`, `node_modules/`, `.next/`, les caches Python ou les bases SQLite.

## Ajout d’un endpoint

1. Définir le schéma Pydantic dans `backend/app/schemas.py`.
2. Ajouter le routeur dans `backend/app/routers/`.
3. Inclure le routeur dans `backend/app/main.py`.
4. Ajouter les tests d’intégration dans `backend/tests/`.
5. Mettre à jour `docs/api.md`.

## Ajout d’une page frontend

1. Créer la page dans `frontend/app/`.
2. Réutiliser les composants de `frontend/components/ui/`.
3. Utiliser `apiFetch` et les types de `frontend/types/` pour l’API.
4. Vérifier `npm run typecheck`, `npm run lint` et `npm run build`.

## Limites de l’environnement de développement

Docker Compose n’est pas disponible dans le sandbox de développement ; la configuration est fournie mais son exécution doit être validée sur une machine avec le plugin Compose. QUESTY AI et les paiements nécessitent leurs providers externes et ne sont pas simulés. L’exécution de code étudiant reste désactivée sans executor Docker isolé configuré.
