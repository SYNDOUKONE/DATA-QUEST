# Vérification mobile & Phase 6

## Backend

```bash
cd backend
.venv/bin/pytest
.venv/bin/python -m compileall -q app migrations tests
JWT_SECRET_KEY=test-secret DATABASE_URL=sqlite:///./alembic_phase6.db .venv/bin/alembic upgrade head
JWT_SECRET_KEY=test-secret DATABASE_URL=sqlite:///./alembic_phase6.db .venv/bin/alembic downgrade base
```

Résultat : **29 tests réussis**, compilation Python réussie et migrations `0001` à `0006` validées en upgrade/downgrade.

Les tests RBAC valident l’interdiction student, la gestion des rôles super-admin, la création/modification de contenu, les announcements publics, les reports et les audit logs.

## Frontend / PWA

```bash
cd frontend
npm run typecheck
npm run lint
npm run build
npm audit --audit-level=high
```

Résultat : typecheck, lint et build Next.js réussis ; **0 vulnérabilité npm**. Les routes `/dashboard/admin` et `/offline` sont incluses. Les icônes PNG 192/512 et le manifest ont été générés et vérifiés.

## Limites

L’installation PWA et la synchronisation offline doivent être testées sur un appareil mobile réel. Docker Compose n’est pas installé dans le sandbox ; son démarrage complet reste à valider sur une machine avec le plugin Compose.
