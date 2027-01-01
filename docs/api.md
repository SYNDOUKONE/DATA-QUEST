# API — Phases 1 à 8

Base locale : `http://localhost:8000/api`.

## Authentification

### Inscription

`POST /auth/register`

```json
{
  "email": "learner@example.com",
  "username": "learner",
  "password": "password123"
}
```

Réponse `201` : profil utilisateur sans mot de passe ni hash.

### Connexion

`POST /auth/login`

```json
{
  "email": "learner@example.com",
  "password": "password123"
}
```

Réponse : `access_token`, `token_type` et `user`.

### Profil courant

`GET /auth/me`

Header requis pour les endpoints-learning :

```text
Authorization: Bearer <access_token>
```

## Learning Engine

### Écoles et parcours

`GET /learning/schools`

Retourne les écoles avec leurs paths, le nombre de leçons et le nombre de leçons terminées par l’utilisateur.

### Détail d’un parcours

`GET /learning/paths/python-fondamentaux`

Retourne les cours, modules et résumés de leçons avec leur état `completed`, `is_unlocked` et `locked_reason`. Les corrections ne sont pas incluses. Dans chaque cours, les leçons sont ordonnées par module puis par position ; une leçon non terminée reste verrouillée jusqu’à la completion de la leçon précédente. Les leçons déjà terminées restent consultables.

### Leçon

`GET /learning/lessons/{id}`

Retourne le contenu structuré et les exercices publics si la leçon est débloquée. `correct_answer` et `explanation` sont exclus avant soumission. Chaque leçon seedée contient au moins cinq exercices et ses traductions `fr`/`en` sont choisies selon la préférence du compte. Une lecture directe d’une leçon verrouillée retourne `403`.

### Soumission d’un exercice

`POST /learning/exercises/{id}/submit`

```json
{"answer": "int"}
```

La réponse contient `is_correct`, la correction, l’explication, les XP éventuellement attribués et le nouveau total XP. Une bonne réponse ne rapporte des XP qu’une seule fois. Quand tous les exercices de la leçon sont réussis, `lesson_completion` contient aussi le résultat de la validation automatique. Une soumission sur une leçon verrouillée retourne `403`.

### Completion d’une leçon

`POST /learning/lessons/{id}/complete`

Crée la progression si tous les exercices sont réussis et attribue les XP de leçon une seule fois. Sans validation complète des exercices, l’API retourne `409`. Si la leçon précédente n’est pas terminée, la completion retourne `403`. Si une progression existe déjà sans transaction XP, la récompense de leçon est récupérée une seule fois. La dernière bonne réponse appelle cette validation automatiquement ; les appels répétés restent idempotents.

### Progression

`GET /learning/progress`

Retourne `total_xp`, `completed_lessons`, `total_lessons`, `completion_rate` et `last_completed_at`.

## Gamification — Phase 3

Tous ces endpoints exigent un jeton JWT.

- `GET /gamification/summary` : XP, niveau, streak, hearts, gems, fuseau, confidentialité et badges.
- `PATCH /gamification/timezone` avec `{"timezone": "Africa/Abidjan"}` : met à jour le fuseau des streaks.
- `PATCH /gamification/privacy` avec `{"is_listed": false}` : contrôle la visibilité au classement.
- `POST /gamification/hearts/recover` : récupère un heart pour 20 gems si possible.
- `GET /gamification/challenges` : liste les défis actifs du jour UTC.
- `POST /gamification/challenges/{slug}/claim` : valide un défi une seule fois et attribue XP/gems.
- `GET /gamification/leaderboards?period=global|weekly|monthly|friends` : retourne les entrées classées par XP avec leur avatar. La période `friends` n’inclut que les amitiés `accepted`.
- `POST /gamification/friends/{username}` : envoie une demande d’amitié `pending` ; elle ne crée pas encore une amitié.
- `GET /gamification/friends` : liste les demandes reçues, envoyées et les amitiés acceptées avec les avatars.
- `POST /gamification/friends/{username}/accept` : accepte une demande reçue ; seul le destinataire peut l’accepter.

Les niveaux sont Beginner, Explorer, Apprentice, Practitioner, Advanced, Expert et Master. Les seuils sont respectivement 0, 100, 300, 600, 1 000, 1 500 et 2 200 XP.

## QUESTY AI — Phase 4

- `POST /ai/tutor` avec `{"question": "...", "lesson_id": 1}` : réponse contextuelle et conversation persistée, en utilisant automatiquement la clé Mistral configurée côté serveur.
- `POST /ai/hints/{exercise_id}` : indice pédagogique sans envoi de la correction au provider.
- `POST /ai/exercises` avec `{"lesson_id": 1, "count": 2, "save": true}` : génération JSON validée et enregistrement, réservé aux instructeurs/administrateurs (`403` pour un étudiant).
- `GET /ai/status` : indique `configured` et `key_source` (`request`, `account`, `server` ou `none`), sans exposer la clé.
- `GET /ai/usage` : requêtes quotidiennes, tokens et limite par minute du client authentifié.

L’en-tête optionnel `X-Mistral-API-Key` peut remplacer ponctuellement la clé, mais il n’est pas requis. `MISTRAL_API_KEY` est prioritaire et utilisée automatiquement ; une clé de compte valide sert de repli si elle est absente. Sans clé utilisable, les endpoints retournent `503`. Les quotas sont isolés par `user_id`, même avec une clé serveur partagée, et les quotas dépassés retournent `429`.

## Freemium — Phase 5

- `GET /subscriptions/plans` : plans actifs avec prix, devise et fonctionnalités.
- `GET /subscriptions/status` : plan courant, statut Premium, période et historique de facturation.
- `POST /subscriptions/checkout` avec `{"plan_slug": "premium", "return_url": "..."}` : crée un paiement pending.
- `POST /subscriptions/cancel` et `POST /subscriptions/resume` : gèrent le renouvellement.

Un checkout pending n’accorde jamais Premium. L’activation nécessite une confirmation du provider de paiement. Sans provider configuré, le checkout retourne `503`.

## Administration — Phase 6

Les endpoints `/admin/*` sont protégés par RBAC :

- `require_content_manager` : instructor, administrator, super_admin pour le catalogue.
- `require_administrator` : administrator, super_admin pour users en lecture, announcements, analytics, reports et audit.
- `require_super_administrator` : super_admin uniquement pour modifier les rôles.

Endpoints principaux : `GET /admin/overview`, `GET/PATCH /admin/users`, `GET /admin/ai-keys`, `PUT/DELETE /admin/users/{id}/ai-key`, `POST/PATCH /admin/schools`, `POST /admin/courses|modules|lessons|exercises`, `PATCH /admin/exercises/{id}`, `GET/POST/PATCH /admin/announcements`, `GET /admin/reports`, `PATCH /admin/reports/{id}`, `GET /admin/ai-usage`, `GET /admin/subscriptions`, `GET /admin/audit-logs`.

Les annonces publiées sont publiques via `GET /announcements`; les apprenants peuvent créer un report via `POST /reports`.

## Pratique et certificats — Phase 7

- `POST /practice/execute` avec `{"language": "python|sql", "code": "..."}` : exécution isolée, ou `503` si le service est indisponible.
- `GET /projects`, `GET /projects/{slug}` et `POST /projects/{id}/submit` : catalogue et soumissions de projets, avec verrouillage tant que les modules requis ne sont pas terminés (`403` pour le détail ou l’envoi).
- `GET /project-submissions` : soumissions du learner.
- `PATCH /admin/project-submissions/{id}` avec `{"status": "approved|rejected"}` : review RBAC.
- Les endpoints historiques `/assessments` restent disponibles pour compatibilité, mais l’interface Pratique ne les affiche plus et ils ne sont pas exigés pour les certificats.
- `POST /certificates/issue` avec `{"learning_path_id": 1}` : émission idempotente après completion de tous les modules et validation des projets requis.
- `GET /certificates/mine`, `GET /certificates/verify/{uid}` et `GET /certificates/{uid}/pdf` : liste, vérification publique et PDF.

## Profil et avatars

- `GET /auth/me` : retourne le compte courant avec son avatar et sa langue `fr` ou `en`.
- `PATCH /profile/avatar` : met à jour partiellement le style, le visage, la couleur ou l’accessoire du compte authentifié.
- `PATCH /profile/language` avec `{"language": "fr|en"}` : enregistre la préférence de langue du compte et localise le catalogue et les leçons.

Voir [docs/profiles.md](profiles.md) pour les valeurs disponibles.

## Production et santé — Phase 8

- `GET /health` : liveness de l’API avec sa version.
- `GET /health/ready` : readiness PostgreSQL et, si `REDIS_REQUIRED=true`, Redis. Retourne `503` si une dépendance obligatoire est indisponible.
- `GET /admin/metrics` : métriques HTTP locales à processus, réservées aux administrateurs.
- Toutes les réponses HTTP ont des en-têtes de sécurité et un `X-Request-ID`; HSTS est actif sur les requêtes HTTPS.

Les erreurs de validation FastAPI utilisent le format standard `detail`. Les identifiants invalides retournent `401`, un compte inactif `403`, et un email ou nom d’utilisateur déjà utilisé `400`.
