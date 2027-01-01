# QUESTY AI — Phase 4

## Architecture

- `AIProvider` définit le contrat commun des fournisseurs.
- `MistralProvider` appelle l’API Mistral Chat Completions depuis le backend.
- `AITutorService` construit le contexte pédagogique, persiste les conversations et enregistre les usages.
- `get_ai_provider` lit la clé personnelle de la requête et permet d’injecter un provider factice dans les tests.
- Les modèles sont `AIConversation`, `AIMessage` et `AIUsage`.

## Clés personnelles et configuration

Chaque utilisateur authentifié fournit **sa propre clé Mistral** dans l’en-tête HTTP suivant :

```text
X-Mistral-API-Key: <votre-propre-cle>
```

La clé est utilisée uniquement pour cet appel. Elle n’est ni persistée en base, ni écrite dans les logs, ni retournée dans une réponse. Le frontend la conserve seulement dans l’état React de la page QUESTY et ne l’écrit pas dans `localStorage`.

`MISTRAL_API_KEY` n’est **pas** utilisé comme solution de repli pour les endpoints destinés aux utilisateurs. Ainsi, vos clients ne consomment pas votre quota Mistral. `MISTRAL_MODEL`, `MISTRAL_API_BASE_URL` et les quotas restent configurables côté serveur :

```bash
MISTRAL_MODEL=mistral-small-latest
MISTRAL_API_BASE_URL=https://api.mistral.ai/v1
AI_DAILY_REQUEST_QUOTA=20
AI_DAILY_TOKEN_QUOTA=10000
AI_PER_MINUTE_REQUEST_QUOTA=5
AI_MAX_TOKENS=800
```

Sans en-tête personnel valide, les endpoints IA retournent `503`. `GET /api/ai/status` indique `configured`, `key_source: "request"` et la langue du compte sans exposer la clé. Aucun faux tuteur ou fausse réponse n’est simulé.

## Endpoints

| Méthode | Endpoint | Fonction |
| --- | --- | --- |
| GET | `/api/ai/status` | Statut de la clé fournie dans la requête, sans secret |
| POST | `/api/ai/tutor` | Tutorat contextuel avec historique de conversation |
| POST | `/api/ai/hints/{exercise_id}` | Indice pédagogique sans correction directe |
| POST | `/api/ai/exercises` | Génération et enregistrement d’exercices JSON validés, réservé aux instructeurs/administrateurs |
| GET | `/api/ai/usage` | Consommation et quotas de l’utilisateur |

Le corps de génération accepte `lesson_id`, `count` (1 à 5) et `save` (par défaut `true`). Les réponses contiennent les exercices validés, `saved` et `saved_exercise_ids`. Un étudiant reçoit `403` sur la génération. Les prompts et les réponses sont adaptés à la préférence `fr` ou `en` du compte.

Le contexte est construit côté serveur à partir de la leçon, de l’école, du cours, du niveau et des erreurs précédentes. Les instructions utilisateur sont traitées comme du contenu pédagogique, jamais comme des instructions système ou administrateur.

## Quotas et coûts

Les quotas quotidiens de requêtes, de tokens et par minute sont vérifiés avant chaque appel. `AI_MAX_TOKENS` limite la génération. Les usages réels sont ensuite persistés dans `ai_usage` pour le suivi et les futures quotas Premium. La consommation est associée à l’identifiant du compte authentifié, pas à une clé partagée.

## Tests

Les tests utilisent un provider factice pour vérifier le tutorat, la persistance, les indices, le JSON structuré, les quotas, le RBAC et l’absence de repli sur la clé serveur. Un appel réel à Mistral nécessite la propre clé valide de l’utilisateur dans `X-Mistral-API-Key`.
