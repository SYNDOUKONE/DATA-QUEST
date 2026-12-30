# Vérification — Phase 7

## Backend

```bash
cd backend
.venv/bin/pytest
JWT_SECRET_KEY=test-secret DATABASE_URL=sqlite:///./alembic_phase7.db .venv/bin/alembic upgrade head
JWT_SECRET_KEY=test-secret DATABASE_URL=sqlite:///./alembic_phase7.db .venv/bin/alembic downgrade base
```

Résultat : **34 tests réussis** et migrations `0001` à `0007` validées en upgrade/downgrade. Les tests couvrent l’abstraction d’exécution, l’indisponibilité par défaut, les projets et leur review, la notation sans fuite des réponses et l’émission, la vérification et le PDF des certificats.

Les warnings restants sont les dépréciations Starlette et ReportLab signalées par pytest.

## Frontend

```bash
cd frontend
npm run typecheck
npm run lint
npm run build
npm audit --audit-level=high
```

Résultat : typecheck, lint et build Next.js réussis ; **0 vulnérabilité npm**. Les routes `/dashboard/practice`, `/dashboard/projects`, `/dashboard/certificates` et `/certificates/[uid]` sont incluses dans le build.

## Limites

Le démon Docker n’est pas disponible dans le sandbox. Le conteneur isolé n’a donc pas été exécuté ici ; les tests utilisent un executor factice et le provider réel retourne explicitement `503` lorsqu’il est indisponible. Le démarrage Docker Compose et l’exécution Python/SQL isolée restent à valider sur une machine Docker.
