# Vérification Phase 5 — Freemium

## Backend

```bash
cd backend
.venv/bin/pytest
.venv/bin/python -m compileall -q app migrations tests
JWT_SECRET_KEY=test-secret DATABASE_URL=sqlite:///./alembic_phase5.db .venv/bin/alembic upgrade head
JWT_SECRET_KEY=test-secret DATABASE_URL=sqlite:///./alembic_phase5.db .venv/bin/alembic downgrade base
```

Résultat : **24 tests réussis**, compilation Python réussie et migrations `0001` à `0005` validées en upgrade/downgrade.

Les tests avec provider de paiement factice valident :

- les plans Free et Premium et le statut Free initial ;
- l’indisponibilité du checkout sans provider configuré (`503`) ;
- l’absence de Premium après un checkout pending ;
- l’activation après confirmation provider ;
- les quotas IA Premium ;
- l’annulation et le retour automatique en Free après expiration.

## Frontend

```bash
cd frontend
npm run typecheck
npm run lint
npm run build
npm audit --audit-level=high
```

Résultat : typecheck, lint et build Next.js réussis ; **0 vulnérabilité npm**. La route `/dashboard/premium` est incluse dans le build.

## Limites externes

Aucun paiement réel n’a été effectué dans le sandbox. Le provider de paiement doit être configuré avec `PAYMENT_API_BASE_URL` et `PAYMENT_API_KEY`. Docker Compose n’est pas installé dans le sandbox ; son démarrage complet reste à valider sur une machine avec le plugin Compose.
