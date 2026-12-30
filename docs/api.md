# API — Phase 1

Base locale : `http://localhost:8000/api`.

## Inscription

`POST /auth/register`

```json
{
  "email": "learner@example.com",
  "username": "learner",
  "password": "password123"
}
```

Réponse `201` : profil utilisateur sans mot de passe ni hash.

## Connexion

`POST /auth/login`

```json
{
  "email": "learner@example.com",
  "password": "password123"
}
```

Réponse : `access_token`, `token_type` et `user`.

## Profil courant

`GET /auth/me`

Header requis :

```text
Authorization: Bearer <access_token>
```

## Santé

`GET /health`

Les erreurs de validation FastAPI utilisent le format standard `detail`. Les identifiants invalides retournent `401`, un compte inactif `403`, et un email ou nom d’utilisateur déjà utilisé `400`.
