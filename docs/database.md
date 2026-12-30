# Base de données — Phases 1 à 3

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

## Learning Engine

La migration `0002_learning_engine.py` ajoute les tables suivantes :

| Table | Rôle |
| --- | --- |
| `schools` | Écoles comme Python Academy |
| `learning_paths` | Parcours rattachés à une école |
| `courses` | Cours d’un parcours |
| `modules` | Modules d’un cours |
| `lessons` | Contenu structuré, position et récompense XP |
| `exercises` | Questions, options, réponse corrigée et explication |
| `user_progress` | Completion unique par utilisateur et leçon |
| `exercise_attempts` | Historique des réponses et corrections |
| `xp_transactions` | Registre auditable des gains XP |

`user_progress` possède la contrainte unique `(user_id, lesson_id)`. `xp_transactions` possède la contrainte unique `(user_id, source_type, source_id)`, qui empêche les rewards dupliqués pour une leçon ou un exercice.

## Gamification — Phase 3

La migration `0003_gamification.py` ajoute :

| Table | Rôle |
| --- | --- |
| `user_stats` | Fuseau, streak, hearts, gems et visibilité du classement |
| `badges` | Catalogue des badges et conditions |
| `user_badges` | Badges débloqués par utilisateur, sans doublon |
| `daily_challenges` | Défis datés avec récompenses XP/gems |
| `challenge_attempts` | Validation unique d’un défi par utilisateur |
| `friendships` | Relations pour le classement Amis |

Les futures phases ajouteront les abonnements, projets, certificats, conversations IA et logs d’administration.
