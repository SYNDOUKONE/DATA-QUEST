# QUESTY AI — Phase 4

## Architecture

- `AIProvider` définit le contrat commun des fournisseurs.
- `MistralProvider` appelle l’API Mistral Chat Completions depuis le backend.
- `AITutorService` construit le contexte pédagogique, persiste les conversations et enregistre les usages.
- `get_ai_provider` permet d’injecter un provider factice dans les tests.
- Les modèles sont `AIConversation`, `AIMessage` et `AIUsage`.

Le frontend ne connaît ni la clé API ni l’URL avec credentials. Seules les variables serveur sont utilisées.

## Configuration

```bash
MISTRAL_API_KEY=your-server-side-key
MISTRAL_MODEL=mistral-small-latest
MISTRAL_API_BASE_URL=https://api.mistral.ai/v1
AI_DAILY_REQUEST_QUOTA=20
AI_DAILY_TOKEN_QUOTA=10000
AI_PER_MINUTE_REQUEST_QUOTA=5
AI_MAX_TOKENS=800
```

Sans `MISTRAL_API_KEY`, ou avec la valeur placeholder de `.env.example`, les endpoints de génération retournent `503` avec un message explicite. `GET /api/ai/status` indique `configured` sans exposer la clé. Aucun faux tuteur ou fausse réponse n’est simulé.

## Endpoints

| Méthode | Endpoint | Fonction |
| --- | --- | --- |
| GET | `/api/ai/status` | Statut de configuration du provider, sans secret |
| POST | `/api/ai/tutor` | Tutorat contextuel avec historique de conversation |
| POST | `/api/ai/hints/{exercise_id}` | Indice pédagogique sans correction directe |
| POST | `/api/ai/exercises` | Génération d’exercices JSON validés |
| GET | `/api/ai/usage` | Consommation et quotas de l’utilisateur |

Le contexte est construit côté serveur à partir de la leçon, de l’école, du cours, du niveau et des erreurs précédentes. Les instructions utilisateur sont traitées comme du contenu pédagogique, jamais comme des instructions système ou administrateur.

## Quotas et coûts

Les quotas quotidiens de requêtes, de tokens et par minute sont vérifiés avant chaque appel. `AI_MAX_TOKENS` limite la génération. Les usages réels sont ensuite persistés dans `ai_usage` pour le suivi et les futures quotas Premium.

## Tests

Les tests utilisent un provider factice pour vérifier le tutorat, la persistance, les indices, le JSON structuré, les quotas et l’absence de clé Mistral. Un appel réel à Mistral nécessite une clé valide configurée dans l’environnement.
