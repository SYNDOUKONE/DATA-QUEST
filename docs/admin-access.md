# Accès administrateur DATA QUEST

Je ne fournis pas d’identifiants, mots de passe, jetons ou secrets dans la conversation. Un administrateur doit utiliser son propre compte et ses propres credentials.

## Premier super-administrateur

Le bootstrap promeut un utilisateur existant, il ne crée pas de compte et ne génère pas de mot de passe.

1. Créez un compte via l’écran d’inscription avec votre propre email et votre propre mot de passe.
2. Dans l’environnement backend, définissez `BOOTSTRAP_SUPER_ADMIN_EMAIL` avec l’email de ce compte.
3. Redémarrez le backend pour exécuter le seed idempotent.
4. Connectez-vous avec vos credentials puis ouvrez `/dashboard/admin`.

```bash
export BOOTSTRAP_SUPER_ADMIN_EMAIL="votre-email@example.com"
# Redémarrez ensuite l’API.
```

Ne mettez jamais cette variable dans le frontend et ne communiquez pas la valeur de `JWT_SECRET_KEY`, `MISTRAL_API_KEY` ou `PAYMENT_API_KEY`.

## Rôles disponibles

- `student` : apprentissage et progression.
- `instructor` : gestion du catalogue pédagogique.
- `administrator` : users, analytics, reports, audit et review des projets.
- `super_admin` : attribution des rôles et administration complète.

Un super_admin peut modifier les rôles depuis l’administration. Pour révoquer un accès compromis, désactivez le compte ou changez son rôle depuis un autre super_admin, puis révoquez les jetons en changeant `JWT_SECRET_KEY` et en redémarrant les services.
