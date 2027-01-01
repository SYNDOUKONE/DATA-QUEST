# Production DATA QUEST — Phase 8

## Sécurité

- Le backend ajoute `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, `Cross-Origin-Opener-Policy` et un `X-Request-ID` à chaque réponse HTTP. HSTS est ajouté lorsque la requête arrive en HTTPS.
- Le frontend ajoute une Content Security Policy, les mêmes protections de cadrage et HSTS dans `frontend/next.config.mjs`. `poweredByHeader` est désactivé et la compression Next.js est activée.
- En production, `JWT_SECRET_KEY` doit faire au moins 32 caractères et ne pas être une valeur de test ou de remplacement. `CORS_ORIGINS` doit contenir des origines explicites, jamais `*`.
- `MISTRAL_API_KEY` doit rester uniquement côté backend et dans le gestionnaire de secrets. QUESTY l’utilise automatiquement lorsque nécessaire ; les quotas sont calculés séparément pour chaque client. Ne jamais l’exposer au frontend, aux logs ou aux réponses API.
- `AI_KEY_ENCRYPTION_KEY` doit être une clé Fernet aléatoire longue si des clés de compte optionnelles sont utilisées. Ces clés sont chiffrées au repos ; ne jamais les journaliser, les afficher ou les committer. Sans cette clé, la gestion des clés de compte retourne `503`.
- Les images Docker utilisent un utilisateur non root. Le frontend installe ses dépendances avec `npm ci`; les conteneurs ont `no-new-privileges` et toutes les capabilities retirées dans Compose.
- Ne jamais monter le socket Docker dans le backend principal. L’exécution de code étudiant doit rester sur un executor isolé dédié, sans secrets, avec réseau désactivé et limites de ressources.

## Health checks et monitoring

- `GET /api/health` : liveness de l’API, sans dépendance externe.
- `GET /api/health/ready` : vérifie PostgreSQL avec `SELECT 1`. Si `REDIS_REQUIRED=true`, vérifie aussi Redis et retourne `503` si une dépendance est indisponible.
- `GET /api/admin/metrics` : métriques HTTP réservées aux rôles administrator et super_admin. Les compteurs incluent requêtes, erreurs 5xx, erreurs 4xx, durée moyenne et routes normalisées.
- `GET /api/admin/overview` : métriques métier existantes (utilisateurs, abonnements, consommation IA et reports).

Les métriques HTTP sont locales à un processus et sont réinitialisées au redémarrage. Avec plusieurs replicas, utiliser les logs du reverse proxy et un collecteur externe comme Prometheus pour une vue agrégée. Ne pas exposer publiquement `/api/admin/metrics`.

## Déploiement Docker Compose

```bash
cp .env.example .env
# Définir ENVIRONMENT=production, un JWT_SECRET_KEY aléatoire long,
# des CORS_ORIGINS explicites et les URLs HTTPS publiques.
docker compose up --build -d
docker compose ps
```

L’image backend exécute `alembic upgrade head` avant Uvicorn. En production, FastAPI ne crée pas le schéma avec `create_all`; les migrations restent la source de vérité. Pour appliquer manuellement une migration :

```bash
docker compose exec backend alembic upgrade head
```

Compose configure `REDIS_REQUIRED=true`, les health checks PostgreSQL, Redis, backend et frontend, ainsi que les dépendances `service_healthy`. Les ports PostgreSQL et Redis ne sont pas publiés sur l’hôte.

Par défaut, le frontend appelle `/api` et Next.js relaie vers `API_PROXY_TARGET`. Derrière un reverse proxy HTTPS, configurer `API_PROXY_TARGET`, `CORS_ORIGINS` et `CERTIFICATE_BASE_URL` avec les URLs appropriées ; si le frontend appelle une API externe, définir aussi `NEXT_PUBLIC_API_URL` avec son URL publique. Ne pas exposer directement PostgreSQL ou Redis.

## CI et audits

Le workflow `.github/workflows/ci.yml` exécute sur chaque PR et push vers `main` :

- tests backend et migrations Alembic upgrade/downgrade ;
- `pip-audit` sur les requirements runtime et développement ;
- typecheck, lint et build Next.js ;
- `npm audit --audit-level=high`.

## Performance et exploitation

- SQLAlchemy utilise `pool_pre_ping` pour détecter les connexions PostgreSQL expirées.
- Next.js produit des pages statiques quand possible, compresse les réponses et sert les assets avec les en-têtes de sécurité.
- Surveiller les health checks, les logs backend/frontend et les métriques admin après chaque déploiement.
- Tester la charge et la bascule Redis/PostgreSQL sur l’infrastructure cible avant le lancement public.

## Limites de validation

Le sandbox ne fournit pas de démon Docker. La configuration Compose, les images et l’exécution réelle des conteneurs isolés doivent donc être validées sur une machine Docker. Les appels Mistral et les paiements externes nécessitent leurs providers et credentials serveur ; ils ne sont pas simulés.
