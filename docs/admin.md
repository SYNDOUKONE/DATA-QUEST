# Administration & RBAC — Phase 6

## Rôles

- `student` : accès apprenant uniquement.
- `instructor` : gestion du catalogue et du contenu pédagogique.
- `administrator` : gestion des utilisateurs (lecture), announcements, analytics, reports et audit.
- `super_admin` : attribution des rôles et actions super-administrateur.

Les dépendances `require_content_manager`, `require_administrator` et `require_super_administrator` appliquent les permissions côté backend. Aucun rôle n’est accepté dans les payloads d’inscription.

## Bootstrap sûr

Pour promouvoir un compte existant sans créer de mot de passe par défaut :

```bash
BOOTSTRAP_SUPER_ADMIN_EMAIL=admin@example.com
```

Au démarrage, si cet utilisateur existe, son rôle devient `super_admin`. Créez d’abord le compte normalement, puis configurez cette variable.

## Endpoints principaux

- `GET /api/admin/overview` : métriques plateforme.
- `GET /api/admin/users` et `PATCH /api/admin/users/{id}` : lecture et gestion des rôles/activation.
- `POST/PATCH /api/admin/schools` : écoles.
- `POST /api/admin/courses`, `/modules`, `/lessons`, `/exercises` : création de contenu.
- `PATCH /api/admin/exercises/{id}` : modification des corrections.
- `GET/POST/PATCH /api/admin/announcements` : announcements.
- `GET /api/admin/reports` et `PATCH /api/admin/reports/{id}` : revue des reports.
- `GET /api/admin/ai-usage`, `/subscriptions`, `/audit-logs` : analytics et audit.
- `GET /api/announcements` : announcements publics publiés.
- `POST /api/reports` : création d’un report par un apprenant.

Chaque action admin est persistée dans `audit_logs` avec acteur, action, entité et date.

## Interface

`/dashboard/admin` est accessible selon le rôle. Les tableaux sont scrollables sur mobile. Les liens Admin dans la navigation et le dashboard sont conditionnés aux rôles autorisés.
