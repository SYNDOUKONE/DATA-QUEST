# Vérification — Catalogue PART 4 et Phase 3

## Backend

```bash
cd backend
.venv/bin/pytest
.venv/bin/python -m compileall -q app migrations tests
JWT_SECRET_KEY=test-secret DATABASE_URL=sqlite:///./alembic_phase3.db .venv/bin/alembic upgrade head
JWT_SECRET_KEY=test-secret DATABASE_URL=sqlite:///./alembic_phase3.db .venv/bin/alembic downgrade base
```

Résultat : **15 tests réussis**, compilation Python réussie et migrations `0001`, `0002`, `0003` validées en upgrade/downgrade.

Le test `test_complete_part4_catalog_is_published` compare chaque école aux modules exacts de `catalog_data.py` : **8 écoles et 113 modules**, chacun avec au moins une leçon et un quiz.

Un smoke test HTTP Uvicorn en loopback a validé :

- la lecture des 8 écoles ;
- le summary avec 8 badges et 5 hearts ;
- un défi quotidien : **+50 XP et +5 gems** ;
- le classement global ;
- la mise à jour du fuseau `Africa/Abidjan`.

## Frontend

```bash
cd frontend
npm run typecheck
npm run lint
npm run build
npm audit --audit-level=high
```

Résultat : typecheck, lint et build Next.js réussis ; **0 vulnérabilité npm**. Le build inclut `/dashboard/classement` en plus du catalogue et du lecteur de leçons.

Les pages `/dashboard/classement` et `/dashboard/parcours` ont également répondu en loopback avec leur état d’authentification initial.

## Limite

Docker Compose n’est pas installé dans le sandbox. Le démarrage complet des services reste à valider sur une machine avec le plugin Compose.
