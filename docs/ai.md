# QUESTY AI — Phase 4

## Architecture

- `AIProvider` définit le contrat commun des fournisseurs.
- `MistralProvider` appelle l’API Mistral Chat Completions depuis le backend.
- `AITutorService` construit le contexte pédagogique, persiste les conversations et enregistre les usages.
- `get_ai_provider` résout la clé pour le compte authentifié et permet d’injecter un provider factice dans les tests.
- Les modèles sont `AIConversation`, `AIMessage`, `AIUsage` et `UserAIKey`.

## Clés Mistral gérées par les administrateurs

Chaque adresse e-mail dispose de son propre compte et de sa propre clé Mistral. Un administrateur ou un super-administrateur ouvre la console `/dashboard/admin`, onglet **Utilisateurs**, puis saisit la clé une seule fois pour le compte concerné. La clé est chiffrée avant son insertion en base et QUESTY la déchiffre automatiquement côté serveur pour les requêtes du compte.

L’utilisateur n’a **pas** à saisir sa clé dans QUESTY, dans le navigateur ou dans une variable d’environnement. Elle n’est pas écrite dans `localStorage`, les logs, les réponses API ou les détails d’audit. Le frontend ne conserve que le statut `configured` et la source de la clé.

La table `user_ai_keys` contient uniquement la clé chiffrée avec Fernet (`cryptography`). La variable serveur `AI_KEY_ENCRYPTION_KEY` doit contenir une clé Fernet aléatoire longue et rester secrète ; ne jamais la committer. Sans cette variable, ou si elle est invalide, l’administration retourne `503` lors de l’enregistrement et QUESTY indique que le provider est indisponible.

`MISTRAL_API_KEY` n’est **pas** utilisé comme solution de repli pour les requêtes des utilisateurs : vos clients ne consomment donc pas votre quota global. `MISTRAL_MODEL`, `MISTRAL_API_BASE_URL` et les quotas restent configurables côté serveur :

```bash
AI_KEY_ENCRYPTION_KEY=replace-with-a-long-random-fernet-key
MISTRAL_MODEL=mistral-small-latest
MISTRAL_API_BASE_URL=https://api.mistral.ai/v1
AI_DAILY_REQUEST_QUOTA=20
AI_DAILY_TOKEN_QUOTA=10000
AI_PER_MINUTE_REQUEST_QUOTA=5
AI_MAX_TOKENS=800
```

L’en-tête optionnel `X-Mistral-API-Key` reste disponible uniquement comme compatibilité ou remplacement ponctuel. Il n’est pas nécessaire pour le fonctionnement normal d’un compte.

`GET /api/ai/status` retourne `configured`, `model`, `language` et `key_source` (`request`, `account` ou `none`) sans exposer la clé. Sans clé de compte, les endpoints IA retournent `503`. Aucun faux tuteur ou fausse réponse n’est simulé.

## Endpoints

| Méthode | Endpoint | Fonction |
| --- | --- | --- |
| GET | `/api/ai/status` | Statut automatique de la clé du compte, sans secret |
| POST | `/api/ai/tutor` | Tutorat contextuel avec historique de conversation |
| POST | `/api/ai/hints/{exercise_id}` | Indice pédagogique sans correction directe |
| POST | `/api/ai/exercises` | Génération et enregistrement d’exercices JSON validés, réservé aux instructeurs/administrateurs |
| GET | `/api/ai/usage` | Consommation et quotas de l’utilisateur |
| GET | `/api/admin/ai-keys` | Liste des comptes et statut de leur clé, réservée aux administrateurs |
| PUT | `/api/admin/users/{user_id}/ai-key` | Enregistrer ou remplacer la clé chiffrée d’un compte |
| DELETE | `/api/admin/users/{user_id}/ai-key` | Supprimer la clé d’un compte |

Le corps de génération accepte `lesson_id`, `count` (1 à 5) et `save` (par défaut `true`). Les réponses contiennent les exercices validés, `saved` et `saved_exercise_ids`. Un étudiant reçoit `403` sur la génération. Les prompts et les réponses sont adaptés à la préférence `fr` ou `en` du compte.

Le contexte est construit côté serveur à partir de la leçon, de l’école, du cours, du niveau et des erreurs précédentes. Les instructions utilisateur sont traitées comme du contenu pédagogique, jamais comme des instructions système ou administrateur.

## Quotas et coûts

Les quotas quotidiens de requêtes, de tokens et par minute sont vérifiés avant chaque appel. `AI_MAX_TOKENS` limite la génération. Les usages réels sont ensuite persistés dans `ai_usage` pour le suivi et les futures quotas Premium. La consommation est associée à l’identifiant du compte authentifié, pas à une clé partagée.

## Tests

Les tests utilisent un provider factice et de fausses clés pour vérifier le tutorat, la persistance, les indices, le JSON structuré, les quotas, le RBAC, le chiffrement au repos, la suppression, l’absence de repli sur la clé serveur et l’utilisation automatique de la clé du compte sans en-tête. Aucun appel réel à Mistral n’est nécessaire pour la validation.
