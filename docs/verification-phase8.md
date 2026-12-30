# Vérification — Phase 8

## Backend et sécurité

```bash
cd backend
.venv/bin/pytest
.venv/bin/pip-audit -r requirements-dev.txt
.venv/bin/python -m compileall -q app migrations tests
JWT_SECRET_KEY=0123456789abcdef0123456789abcdef DATABASE_URL=sqlite:///./alembic_phase8.db .venv/bin/alembic upgrade head
JWT_SECRET_KEY=0123456789abcdef0123456789abcdef DATABASE_URL=sqlite:///./alembic_phase8.db .venv/bin/alembic downgrade base
```

Résultat local : **38 tests réussis** (un warning de dépréciation Starlette/httpx), compilation Python réussie, migrations `0001` à `0007` validées en upgrade/downgrade et **aucune vulnérabilité Python connue** détectée par pip-audit.

Les tests Phase 8 couvrent les en-têtes de sécurité, l’identifiant de requête, la readiness PostgreSQL/Redis, la validation de configuration production et les métriques HTTP protégées par RBAC. Le PDF de certificat est également vérifié comme un document PDF 1.4 d’une page.

## Frontend

```bash
cd frontend
npm run typecheck
npm run lint
npm run build
npm audit --audit-level=high
```

Résultat : `npm ci`, typecheck, lint et build Next.js réussis ; **0 vulnérabilité npm**. La configuration de sécurité est confirmée à runtime par les en-têtes HTTP. npm signale la dépréciation d’ESLint 9.39.5 ; la version compatible avec les plugins Next.js est conservée et sa mise à jour reste à planifier.

## CI/CD

Le workflow GitHub Actions exécute les mêmes tests, migrations et audits sur les PR et les pushes vers `main`. Son exécution complète doit être observée sur la PR de cette phase.

## Limites

Docker Compose et l’exécution Docker réelle ne peuvent pas être lancés dans le sandbox faute de démon Docker. Le PDF a été validé avec le détecteur de type de fichier `file` (`PDF document, version 1.4, 1 page(s)`). Les providers Mistral, paiement et l’infrastructure cloud restent à configurer sur la cible de production.
