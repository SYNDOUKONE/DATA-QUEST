# Base de données — Phases 1 à 8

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
| `role` | String(20) | Non nul : student, instructor, administrator ou super_admin |
| `language` | String(2) | Non nul : `fr` ou `en`, français par défaut |
| `avatar` | JSON | Non nul : style, visage, couleur et accessoire de l’avatar |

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

## Langues et traductions

La migration `0011_language_and_translations.py` ajoute `users.language` et des colonnes JSON de traductions sur `schools`, `learning_paths`, `courses`, `modules`, `lessons` (`content_translations`) et `exercises` (`translations`). Les valeurs existantes sont initialisées à `fr` ou `{}` ; les contenus sans traduction utilisent automatiquement la version française.

Le seed enrichit les 113 leçons avec cinq exercices bilingues sans supprimer les tentatives, la progression ou les exercices personnalisés.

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

La migration `0013_friend_request_status.py` ajoute `friendships.status` (`pending` ou `accepted`). Les relations existantes sont marquées `accepted` ; une nouvelle demande reste `pending` jusqu’à son acceptation par le destinataire.

## QUESTY AI — Phase 4

La migration `0004_ai.py` ajoute `ai_conversations`, `ai_messages` et `ai_usage` pour persister les conversations, messages et la consommation des providers.

La migration `0012_user_ai_keys.py` ajoute `user_ai_keys` : une clé unique par utilisateur, avec `encrypted_key` chiffrée, et les dates de création/modification. La clé Mistral en clair n’est jamais stockée dans cette table. La suppression d’un utilisateur supprime en cascade sa clé.

## Freemium — Phase 5

La migration `0005_subscriptions.py` ajoute `subscription_plans`, `user_subscriptions` et `payments` pour les plans configurables, les périodes d’abonnement et l’historique des paiements.

## Administration — Phase 6

La migration `0006_admin.py` ajoute le rôle `users.role`, `audit_logs`, `announcements` et `reports`.

## Profils et avatars

La migration `0008_profile_avatars.py` ajoute `users.avatar` et initialise les comptes existants avec le style Drôle, violet et sans accessoire. La migration `0010_avatar_faces.py` ajoute le visage `smile` aux avatars existants.

## Pratique et certificats — Phase 7

La migration `0007_practice.py` ajoute `projects`, `project_submissions`, `assessments`, `assessment_attempts` et `certificates`.

- `projects` contient les objectifs, prérequis, dataset, instructions, livrables, rubriques et `module_ids`, la liste des modules requis pour le débloquer.
- La migration `0009_project_module_access.py` rattache les projets seedés à leurs modules et rend cette colonne non nulle.
- `project_submissions` suit le statut `pending`, `approved` ou `rejected` d’une soumission.
- `assessments.questions` stocke les questions JSON ; les réponses correctes restent exclues des lectures publiques.
- `assessment_attempts` persiste score et réussite.
- `certificates` possède une contrainte unique sur `certificate_uid` ; l’émission est également idempotente par utilisateur et parcours dans le service.
