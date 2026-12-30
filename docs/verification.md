# Vérification Phase 1

## Backend

Commandes exécutées depuis `backend/` :

```bash
.venv/bin/pytest
.venv/bin/python -m compileall -q app migrations tests
JWT_SECRET_KEY=test-secret DATABASE_URL=sqlite:///./alembic_test.db .venv/bin/alembic upgrade head
JWT_SECRET_KEY=test-secret DATABASE_URL=sqlite:///./alembic_test.db .venv/bin/alembic downgrade base
```

Résultat : 6 tests réussis, compilation Python réussie, migration et downgrade Alembic réussis.

Un smoke test Uvicorn en loopback a également validé `GET /api/health`, `POST /api/auth/register` et `POST /api/auth/login`.

## Frontend

Commandes exécutées depuis `frontend/` :

```bash
npm run typecheck
npm run lint
npm run build
npm audit --audit-level=high
```

Résultat : typecheck, lint et build Next.js réussis ; audit sans vulnérabilité.

Un smoke test `next start` en loopback a validé les pages `/` et `/login`.

## Limite

Docker Compose n’est pas installé dans le sandbox. La configuration Docker Compose et les Dockerfiles sont fournis, mais le démarrage complet des quatre services reste à valider sur une machine disposant du plugin Compose.
