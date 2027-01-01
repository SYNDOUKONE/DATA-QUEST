# QUESTY AI — Phase 4

## Architecture

- `AIProvider` définit le contrat commun des fournisseurs.
- `MistralProvider` appelle l’API Mistral Chat Completions depuis le backend.
- `AITutorService` construit le contexte pédagogique, persiste les conversations et enregistre les usages.
- `get_ai_provider` résout la clé pour la requête et permet d’injecter un provider factice dans les tests.
- Les modèles sont `AIConversation`, `AIMessage`, `AIUsage` et `UserAIKey`.

## Clé Mistral serveur et quotas par client

Configurez `MISTRAL_API_KEY` côté serveur. QUESTY utilise automatiquement cette clé pour tous les clients lorsqu’elle est configurée. L’utilisateur n’a rien à saisir dans QUESTY, dans le navigateur ou dans une variable d’environnement. La clé n’est jamais écrite dans `localStorage`, les logs ou les réponses API.

La consommation est persistée dans `ai_usage` avec le `user_id` du client authentifié. Les quotas quotidiens de requêtes, de tokens et par minute sont donc calculés séparément pour chaque client, même si tous utilisent la même clé Mistral serveur. Un client ne consomme pas le quota d’un autre client.

Les clés de compte restent optionnelles : un administrateur peut en enregistrer une dans `/dashboard/admin`, onglet **Utilisateurs**. Elles sont chiffrées avec Fernet dans `user_ai_keys` et servent de repli pour leur compte si `MISTRAL_API_KEY` n’est pas configurée. `AI_KEY_ENCRYPTION_KEY` doit contenir une clé Fernet aléatoire longue et rester secrète. L’en-tête optionnel `X-Mistral-API-Key` reste disponible comme remplacement ponctuel.

```bash
MISTRAL_API_KEY=replace-with-your-server-side-key
AI_KEY_ENCRYPTION_KEY=replace-with-a-long-random-fernet-key
MISTRAL_MODEL=mistral-small-latest
MISTRAL_API_BASE_URL=https://api.mistral.ai/v1
AI_DAILY_REQUEST_QUOTA=20
AI_DAILY_TOKEN_QUOTA=10000
AI_PER_MINUTE_REQUEST_QUOTA=5
AI_MAX_TOKENS=800
```

`GET /api/ai/status` retourne `configured`, `model`, `language` et `key_source` (`request`, `account`, `server` ou `none`) sans exposer la clé. Sans clé utilisable, les endpoints IA retournent `503`. Aucun faux tuteur ou fausse réponse n’est simulé.

## Endpoints

| Méthode | Endpoint | Fonction |
| --- | --- | --- |
| GET | `/api/ai/status` | Statut automatique de la clé, sans secret |
| POST | `/api/ai/tutor` | Tutorat contextuel avec historique de conversation |
| POST | `/api/ai/hints/{exercise_id}` | Indice pédagogique sans correction directe |
| POST | `/api/ai/exercises` | Génération et enregistrement d’exercices JSON validés, réservé aux instructeurs/administrateurs |
| GET | `/api/ai/usage` | Consommation et quotas du client authentifié |
| GET | `/api/admin/ai-keys` | Statut des clés de compte optionnelles, réservé aux administrateurs |
| PUT | `/api/admin/users/{user_id}/ai-key` | Enregistrer ou remplacer la clé chiffrée d’un compte |
| DELETE | `/api/admin/users/{user_id}/ai-key` | Supprimer la clé de compte optionnelle |

Le corps de génération accepte `lesson_id`, `count` (1 à 5) et `save` (par défaut `true`). Les réponses contiennent les exercices validés, `saved` et `saved_exercise_ids`. Un étudiant reçoit `403` sur la génération. Les prompts et les réponses sont adaptés à la préférence `fr` ou `en` du compte.

Le contexte est construit côté serveur à partir de la leçon, de l’école, du cours, du niveau et des erreurs précédentes. Les instructions utilisateur sont traitées comme du contenu pédagogique, jamais comme des instructions système ou administrateur.

## Quotas et coûts

Les quotas quotidiens de requêtes, de tokens et par minute sont vérifiés avant chaque appel. `AI_MAX_TOKENS` limite la génération. Les usages réels sont persistés dans `ai_usage` pour le suivi et les quotas Premium. Les limites Free ou Premium sont appliquées au compte authentifié, indépendamment de la clé Mistral partagée.

## Tests

Les tests utilisent un provider factice et de fausses clés pour vérifier le tutorat, la persistance, les indices, le JSON structuré, les quotas, le RBAC, le chiffrement au repos, la suppression, l’utilisation automatique de la clé serveur sans en-tête et l’isolation des quotas entre deux clients. Aucun appel réel à Mistral n’est nécessaire pour la validation.
