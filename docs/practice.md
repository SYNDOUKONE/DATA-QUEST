# Pratique, projets et certificats — Phase 7

## Exécution de code

`POST /api/practice/execute` accepte du Python ou du SQL pour un utilisateur authentifié. L’exécution ne se fait jamais dans le processus FastAPI.

Le provider `DockerCodeExecutor` lance un conteneur éphémère avec :

- réseau `none`, système de fichiers racine en lecture seule et toutes les capabilities retirées ;
- utilisateur non privilégié `65532:65532` et option `no-new-privileges` ;
- limites de `128m` de mémoire, `0.5` CPU et `64` processus ;
- montage du seul script en lecture seule et timeout configurable ;
- sortie tronquée à `CODE_EXECUTION_MAX_CHARS` caractères.

Le SQL est exécuté dans SQLite en mémoire dans ce conteneur isolé ; il ne se connecte pas à la base PostgreSQL de la plateforme.

L’exécution est désactivée par défaut avec `CODE_EXECUTION_ENABLED=false`. Sans Docker disponible, l’API retourne `503` au lieu de simuler une exécution. `GET /api/practice/status` permet au frontend d’afficher cette configuration sans bloquer les évaluations.

```bash
export CODE_EXECUTION_ENABLED=true
# Le démon Docker de l’hôte doit être accessible au backend.
```

## Projets

Quatre projets sont seedés : nettoyage de données Python, pipeline PySpark ETL, chatbot RAG et déploiement d’un modèle ML avec FastAPI.

- `GET /api/projects` et `GET /api/projects/{slug}` listent les projets publiés.
- Chaque projet seedé est lié à des modules via `projects.module_ids`. Tant qu’un module requis n’est pas terminé, sa liste reste masquée (`objectives`, `prerequisites`, `dataset`, `instructions`, `deliverables` et `rubric` sont vidés), son détail retourne `403` et sa soumission est refusée avec `403`.
- Après completion de tous les modules requis, le projet devient lisible et son envoi est possible. Un projet sans module associé reste accessible pour les contenus personnalisés existants.
- `POST /api/projects/{id}/submit` enregistre une soumission `pending` uniquement après ce déblocage.
- `GET /api/project-submissions` retourne les soumissions du learner.
- `PATCH /api/admin/project-submissions/{id}` permet à un administrator ou super_admin d’approuver ou de refuser une soumission.

## Évaluations

Les examens Python et SQL Fundamentals sont seedés. Les questions publiques n’incluent ni `correct_answer` ni `explanation` avant la soumission.

- `GET /api/assessments?learning_path_id=<id>` liste les examens.
- `GET /api/assessments/{id}` retourne les questions publiques.
- `POST /api/assessments/{id}/attempt` note les réponses, persiste la tentative et retourne les corrections après submission.

Le score est en pourcentage et la réussite dépend du `passing_score` de l’examen.

## Certificats

Un certificat est délivré pour un parcours lorsque :

1. tous ses modules sont terminés, c’est-à-dire que toutes leurs leçons publiées sont terminées ;
2. tous ses examens liés ont une tentative réussie ;
3. tous les projets publiés de son école ont une soumission approuvée.

`POST /api/certificates/issue` est idempotent pour un couple utilisateur/parcours. Le certificat possède un identifiant unique et représente une certification émise par DATA QUEST, pas un diplôme académique accrédité.

- `GET /api/certificates/mine` liste les certificats du learner.
- `GET /api/certificates/verify/{uid}` permet la vérification publique.
- `GET /api/certificates/{uid}/pdf` génère un PDF 1.4 avec le générateur standard de la plateforme, sans dépendance d’image.
- `/certificates/{uid}` affiche la page publique de vérification.

`CERTIFICATE_BASE_URL` doit être l’URL publique du frontend en production.
