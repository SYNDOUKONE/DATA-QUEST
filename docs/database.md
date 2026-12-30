# Base de données — Phase 1

## Table `users`

| Colonne | Type | Contraintes |
| --- | --- | --- |
| `id` | Integer | Clé primaire auto-incrémentée |
| `email` | String(255) | Unique, indexée, non nul |
| `username` | String(50) | Unique, indexée, non nul |
| `hashed_password` | String(255) | Non nul |
| `is_active` | Boolean | Non nul, vrai par défaut |
| `created_at` | DateTime timezone | Non nul |
| `updated_at` | DateTime timezone | Non nul |

La migration initiale est `backend/migrations/versions/0001_create_users.py`.

Les futurs modules ajouteront les écoles, parcours, leçons, exercices, progression, transactions XP, abonnements, projets, certificats et conversations IA dans des tables normalisées. Les transactions XP seront auditables et protégées contre les doublons.
