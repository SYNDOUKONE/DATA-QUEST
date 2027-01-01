# Architecture DATA QUEST — Phases 1 à 8

## Principe

Une architecture modulaire en monorepo est privilégiée aux microservices pour faciliter le développement, les tests et le déploiement initial.

```text
Navigateur / PWA
      |
      v
Next.js frontend
      |  REST JSON / JWT
      v
FastAPI backend
      |                 |
      v                 v
PostgreSQL            Redis
```

## Modules frontend

- `app/` : pages publiques, authentification, tableau de bord, catalogue et lecteur de leçon.
- `components/` : shell responsive, provider d’authentification, QUESTY, cartes d’exercices et composants UI.
- `lib/api.ts` et `lib/learning-api.ts` : clients HTTP typés.
- `types/` : contrats TypeScript partagés avec l’API.

## Modules backend

- `app/config.py` : configuration par variables d’environnement et validation de la configuration production.
- `app/middleware.py` : en-têtes de sécurité et identifiant de requête.
- `app/monitoring.py` : métriques HTTP locales à processus, accessibles via l’administration.
- `app/database.py` : engine SQLAlchemy et session avec `pool_pre_ping`.
- `app/models.py` : utilisateurs, avatars et graphe pédagogique.
- `app/avatars.py` et `app/routers/profile.py` : valeurs d’avatar et personnalisation du compte courant.
- `app/security.py` : bcrypt et JWT.
- `app/deps.py` : dépendance d’authentification.
- `app/catalog_data.py` : définition des 8 écoles et de leurs 113 modules PART 4.
- `app/seed.py` et `app/gamification_seed.py` : catalogue, badges et défis idempotents.
- `app/learning_service.py` : corrections, progression et rewards XP.
- `app/gamification_service.py` : niveaux, streaks, hearts, gems, badges, défis, demandes d’amis avec acceptation et classements avec avatars.
- `app/ai/` : provider Mistral, service QUESTY, prompts, quotas et schémas.
- `app/payments/` et `app/subscription_service.py` : provider de paiement abstrait et workflows freemium.
- `app/admin_service.py` et `app/routers/admin.py` : RBAC, analytics, announcements, reports, audit et review des projets.
- `app/practice/` : abstraction d’exécution et provider Docker isolé.
- `app/practice_service.py`, `app/certificate_pdf.py` et `app/routers/practice.py` : projets, certificats et PDF ; les endpoints d’évaluations historiques restent compatibles mais ne sont plus utilisés par l’interface.
- `frontend/next.config.mjs` : en-têtes de sécurité, CSP, compression et configuration de production Next.js.
- `frontend/components/user-avatar.tsx` et `frontend/app/dashboard/profil/` : avatars SVG originaux et page de personnalisation.
- `frontend/public/` : manifest PWA, icônes et service worker.
- `app/routers/` : endpoints auth, health/readiness, learning, gamification, AI, subscriptions, practice et administration.
- `migrations/` : schéma versionné avec Alembic.

## Décisions

- Les secrets restent côté serveur.
- Les mots de passe ne sont jamais stockés en clair.
- Les corrections et explications ne sont exposées qu’après soumission d’un exercice.
- Les completion et transactions XP sont idempotentes pour éviter les doubles récompenses.
- Les fonctionnalités non disponibles sont marquées avec leur phase dans l’interface.
- PostgreSQL est le stockage principal. Redis est configuré pour le cache et les quotas de production et peut être obligatoire pour la readiness.
- En production, les migrations Alembic sont exécutées avant Uvicorn ; FastAPI ne crée pas le schéma avec `create_all`.
- Le code étudiant n’est jamais exécuté dans le backend : il utilise un conteneur Docker isolé, sans réseau ni accès aux secrets.
