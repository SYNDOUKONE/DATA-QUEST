# Vérification Phase 4 — QUESTY AI

## Backend

```bash
cd backend
.venv/bin/pytest
.venv/bin/python -m compileall -q app migrations tests
JWT_SECRET_KEY=test-secret DATABASE_URL=sqlite:///./alembic_phase4.db .venv/bin/alembic upgrade head
JWT_SECRET_KEY=test-secret DATABASE_URL=sqlite:///./alembic_phase4.db .venv/bin/alembic downgrade base
```

Résultat : **20 tests réussis**, compilation Python réussie et migrations `0001` à `0004` validées en upgrade/downgrade.

Les tests avec provider factice valident :

- le tutorat contextuel et la persistance des conversations/usages ;
- les indices sans correction envoyée au provider ;
- la génération d’exercices en JSON structuré ;
- le blocage des quotas ;
- l’exigence d’une clé Mistral côté serveur.

## Frontend

```bash
cd frontend
npm run typecheck
npm run lint
npm run build
npm audit --audit-level=high
```

Résultat : typecheck, lint et build Next.js réussis ; **0 vulnérabilité npm**. La route `/dashboard/questy` est incluse dans le build.

## Limite externe

Aucun appel réel à l’API Mistral n’a été effectué dans le sandbox, car aucune clé API n’y est configurée. L’implémentation réelle est fournie dans `MistralProvider`; sans `MISTRAL_API_KEY`, l’API retourne `503` au lieu de simuler une réponse.

Docker Compose n’est pas installé dans le sandbox ; son démarrage complet reste à valider sur une machine avec le plugin Compose.
