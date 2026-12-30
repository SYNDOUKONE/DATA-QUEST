# Vérification Phase 2 — Learning Engine

## Backend

Commandes exécutées depuis `backend/` :

```bash
.venv/bin/pytest
.venv/bin/python -m compileall -q app migrations tests
JWT_SECRET_KEY=test-secret DATABASE_URL=sqlite:///./alembic_phase2.db .venv/bin/alembic upgrade head
JWT_SECRET_KEY=test-secret DATABASE_URL=sqlite:///./alembic_phase2.db .venv/bin/alembic downgrade base
```

Résultat : **10 tests réussis**, compilation Python réussie et migrations `0001` + `0002` validées en upgrade/downgrade.

Un smoke test HTTP Uvicorn en loopback a validé le parcours complet :

1. inscription et connexion ;
2. lecture de Python Academy et du parcours `python-fondamentaux` ;
3. lecture d’une leçon sans correction exposée ;
4. soumission d’un quiz correct : **+20 XP** ;
5. completion de la leçon : **+10 XP** ;
6. progression persistée à **30 XP** et **1 leçon terminée**.

## Frontend

Commandes exécutées depuis `frontend/` :

```bash
npm run typecheck
npm run lint
npm run build
npm audit --audit-level=high
```

Résultat : typecheck, lint et build Next.js réussis ; audit sans vulnérabilité. Les routes `/dashboard/parcours`, `/dashboard/parcours/[slug]` et `/dashboard/lecons/[id]` sont incluses dans le build.

## Limite

Docker Compose n’est pas installé dans le sandbox. La configuration est fournie, mais le démarrage complet des services reste à valider sur une machine avec le plugin Compose.
