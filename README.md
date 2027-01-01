# DATA QUEST

**Learn Data. Build Intelligence. Level Up.**

DATA QUEST est une académie interactive et gamifiée pour apprendre le Big Data, la Data Science et l’Intelligence Artificielle. Ce repository contient les **Phases 1 à 8** : application Next.js/PWA, API FastAPI, authentification JWT, PostgreSQL, Redis, Docker Compose, catalogue complet de **8 écoles et 113 modules**, Learning Engine, gamification, QUESTY AI, freemium, administration RBAC, projets, exécution isolée et certificats.

## Stack

- Frontend : Next.js, React, TypeScript, Tailwind CSS, composants UI réutilisables, Lucide, Framer Motion et Recharts.
- Backend : Python 3.12, FastAPI, SQLAlchemy, Pydantic et Alembic.
- Données : PostgreSQL et Redis.
- Authentification : inscription, connexion, bcrypt et JWT.
- Learning Engine : écoles, parcours, cours, modules, leçons, exercices, corrections et progression.
- Gamification : niveaux, streaks avec fuseau horaire, hearts, gems, badges, défis quotidiens, demandes d’amis avec acceptation, avatars et classements.
- IA : QUESTY AI avec Mistral API derrière une abstraction de provider, contexte pédagogique, clé serveur automatique et quotas isolés par client.
- Freemium : plans configurables, subscriptions, payments, quotas Premium, annulation et expiration.
- Mobile/PWA : manifest installable, icônes, service worker, page offline, page `/install` et guide Android/iOS.
- Administration : rôles student/instructor/administrator/super_admin, RBAC, analytics, announcements, reports et audit.
- Pratique : exécution Python/SQL dans des conteneurs isolés ou WebAssembly, projets avec review et certificats vérifiables en PDF.
- Production : en-têtes de sécurité, validation de configuration, health/readiness, métriques admin, images non root, CI et audits de dépendances.
- Profils : avatar original personnalisable par compte avec styles Drôle, Sérieux et Rigolo, six visages, neuf couleurs et huit accessoires sauvegardés sur le serveur, avec avatar surprise et réinitialisation.

## Écosystème pédagogique

Le catalogue PART 4 est défini dans `backend/app/catalog_data.py` :

1. Python Academy
2. SQL Academy
3. Data Science
4. Machine Learning
5. Deep Learning
6. Big Data Engineering
7. Generative AI
8. MLOps & Cloud

Chaque module dispose d’une leçon structurée et d’au moins **cinq exercices corrigés**, en français et en anglais. Les trois premières leçons Python conservent leurs contenus détaillés d’origine. La préférence de langue du compte est modifiable depuis la navigation. Dans chaque cours, une leçon non terminée reste verrouillée jusqu’à la validation de la leçon précédente ; l’interface et l’API appliquent cette règle. La navigation, les leçons et les exercices sont adaptés aux petits écrans mobiles.

## Structure

```text
.
├── backend/                 # API, modèles, catalogue, seed, migrations et tests
├── frontend/                # Application Next.js, catalogue, leçons et gamification
├── docs/                    # Architecture, base de données, API, production et vérifications
├── .github/workflows/ci.yml # Tests, migrations et audits automatisés
├── docker-compose.yml
├── .env.example
└── README.md
```

## Démarrage

### Docker Compose

Prérequis : Docker avec le plugin Compose.

```bash
cp .env.example .env
# Remplacer JWT_SECRET_KEY par une valeur aléatoire longue.
docker compose up --build
```

- Frontend : [http://localhost:3000](http://localhost:3000)
- API : [http://localhost:8000](http://localhost:8000)
- Documentation interactive : [http://localhost:8000/docs](http://localhost:8000/docs)

Le conteneur backend exécute les migrations Alembic avant Uvicorn, puis insère idempotamment le catalogue et les badges/défis. En production, le schéma n’est pas créé avec `create_all`.

Par défaut, le frontend utilise `/api` et Next.js relaie les requêtes vers `API_PROXY_TARGET` (localement `http://127.0.0.1:8000/api`, dans Compose `http://backend:8000/api`). Cette configuration same-origin évite les erreurs CORS et les appels vers le mauvais hôte. Les ports Compose sont liés à `127.0.0.1` par défaut.

### Développement local

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
export JWT_SECRET_KEY="une-cle-locale-longue-et-aleatoire"
export DATABASE_URL="sqlite:///./dataquest.db"
export CORS_ORIGINS="http://127.0.0.1:3000"
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

```bash
cd frontend
npm ci
NEXT_PUBLIC_API_URL=/api API_PROXY_TARGET=http://127.0.0.1:8000/api \
  npm run dev -- --hostname 127.0.0.1 --port 3000
```

## Installation sur téléphone

Après un déploiement HTTPS accessible depuis votre téléphone, ouvrez `/install` ou consultez [docs/mobile-install.md](docs/mobile-install.md) pour les instructions Android/Chrome et iPhone/Safari.

## Tests et vérifications

```bash
cd backend
pytest
pip-audit -r requirements-dev.txt

cd ../frontend
npm run typecheck
npm run lint
npm run build
npm audit --audit-level=high
```

Les tests couvrent l’authentification, les avatars, la préférence de langue, les 113 leçons avec au moins cinq exercices bilingues, la génération IA réservée aux contenus et l’absence de clé serveur partagée, le catalogue complet PART 4, les leçons, les quiz, la progression, les XP idempotents, la gamification, la pratique, les certificats, les en-têtes de sécurité, la readiness et les métriques admin. La CI exécute aussi les migrations et les audits Python/npm.

## API principale

| Méthode | Endpoint | Description |
| --- | --- | --- |
| POST | `/api/auth/register` | Créer un compte |
| POST | `/api/auth/login` | Obtenir un jeton JWT |
| GET | `/api/auth/me` | Profil utilisateur et avatar |
| PATCH | `/api/profile/avatar` | Personnaliser son avatar |
| PATCH | `/api/profile/language` | Choisir la langue française ou anglaise du compte |
| GET | `/api/learning/schools` | Lister les 8 écoles et parcours |
| GET | `/api/learning/paths/{slug}` | Lire un parcours et ses modules |
| GET | `/api/learning/lessons/{id}` | Lire une leçon sans corrections |
| POST | `/api/learning/exercises/{id}/submit` | Soumettre une réponse |
| POST | `/api/learning/lessons/{id}/complete` | Terminer une leçon |
| GET | `/api/learning/progress` | Lire la progression |
| GET | `/api/gamification/summary` | Niveaux, streak, hearts, gems et badges |
| GET | `/api/gamification/challenges` | Lister les défis du jour |
| POST | `/api/gamification/challenges/{slug}/claim` | Valider un défi |
| GET | `/api/gamification/leaderboards?period=global` | Classement avec avatars, global, weekly, monthly ou amis acceptés |
| POST | `/api/gamification/friends/{username}` | Envoyer une demande d’amitié |
| GET | `/api/gamification/friends` | Lister les demandes et amitiés avec avatars |
| POST | `/api/gamification/friends/{username}/accept` | Accepter une demande reçue |
| PATCH | `/api/gamification/timezone` | Changer le fuseau des streaks |
| PATCH | `/api/gamification/privacy` | Contrôler la visibilité au classement |
| GET | `/api/ai/status` | Vérifier si la clé Mistral serveur ou de compte est disponible, sans l’exposer |
| POST | `/api/ai/tutor` | Discuter avec QUESTY AI avec la clé serveur automatique et un quota par client |
| POST | `/api/ai/hints/{id}` | Obtenir un indice sans réponse directe |
| POST | `/api/ai/exercises` | Générer et enregistrer des exercices JSON validés (instructeur/admin) |
| GET | `/api/ai/usage` | Consulter les quotas et la consommation IA |
| GET | `/api/subscriptions/plans` | Lister les formules Free et Premium |
| GET | `/api/subscriptions/status` | Statut d’abonnement et historique |
| POST | `/api/subscriptions/checkout` | Créer un checkout provider |
| POST | `/api/subscriptions/cancel` | Annuler au prochain renouvellement |
| POST | `/api/subscriptions/resume` | Réactiver le renouvellement |
| GET | `/api/health` | Liveness de l’API |
| GET | `/api/health/ready` | Readiness PostgreSQL et Redis obligatoire |
| GET | `/api/admin/overview` | Métriques métier administration |
| GET | `/api/admin/metrics` | Métriques HTTP réservées aux administrateurs |
| GET/PATCH | `/api/admin/users` | Gestion des utilisateurs et rôles |
| GET/PUT/DELETE | `/api/admin/ai-keys`, `/api/admin/users/{id}/ai-key` | Gérer les clés Mistral de compte optionnelles et chiffrées |
| GET/POST/PATCH | `/api/admin/schools` | Gestion des écoles |
| GET | `/api/admin/audit-logs` | Journal d’audit |
| GET | `/api/announcements` | Annonces publiques publiées |
| GET | `/api/practice/status` | Vérifier la configuration de l’exécution isolée |
| POST | `/api/practice/execute` | Exécuter Python/SQL dans un conteneur isolé |
| GET | `/api/projects`, `/api/projects/{slug}` | Lister les projets ou en lire le détail |
| POST | `/api/projects/{id}/submit` | Soumettre un projet pour review |
| POST | `/api/certificates/issue` | Émettre un certificat après validation |
| GET | `/api/certificates/verify/{uid}` | Vérifier publiquement un certificat |
| GET | `/api/certificates/{uid}/pdf` | Télécharger le certificat PDF |

## Feuille de route

- **Phase 1 — Foundation** : livrée.
- **Phase 2 — Learning Engine** : livrée.
- **Phase 3 — Gamification** : livrée.
- **Phase 4 — AI** : livrée avec QUESTY AI, Mistral API, contexte et quotas.
- **Phase 5 — Premium** : livrée avec plans freemium, quotas Premium et workflows d’abonnement.
- **Phase 6 — Admin** : livrée avec RBAC, gestion du contenu, utilisateurs, analytics, announcements, reports et audit.
- **Phase 7 — Pratique** : livrée avec environnements isolés, projets et certificats.
- **Phase 8 — Production** : livrée avec sécurité, health/readiness, monitoring, CI, audits, images durcies et guide de déploiement.

## Accès administrateur

Pour créer ou réinitialiser un super-administrateur sans partager de credentials, consultez [docs/admin-access.md](docs/admin-access.md).

## Sécurité

Ne jamais committer `.env`, de clés API ou de secrets. Les corrections sont exposées seulement après soumission. Les rewards XP, défis et badges sont idempotents côté serveur, y compris la récupération d’une récompense de leçon manquante. En production, un JWT secret long et des CORS explicites sont obligatoires. L’exécution de code étudiant est désactivée par défaut et exige un executor isolé ; les paiements restent indisponibles tant que leur provider n’est pas configuré. QUESTY utilise automatiquement `MISTRAL_API_KEY` côté serveur lorsque nécessaire, avec des quotas isolés par client ; les clés de compte optionnelles restent chiffrées. Voir [docs/ai.md](docs/ai.md) et [docs/production.md](docs/production.md).
