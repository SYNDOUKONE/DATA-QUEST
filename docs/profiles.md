# Profils et avatars DATA QUEST

Chaque compte possède un avatar original persisté dans `users.avatar`. Aucun avatar n’est stocké uniquement dans le navigateur.

## Personnalisation

- Styles : `funny` (Drôle), `serious` (Sérieux), `silly` (Rigolo).
- Couleurs : violet, bleu, vert, orange et rose.
- Accessoires : aucun, lunettes, chapeau ou casque.
- Valeur initiale : Drôle, violet, sans accessoire.

Les avatars sont dessinés en SVG original dans `frontend/components/user-avatar.tsx`, sans image externe ni dépendance supplémentaire.

## API

`PATCH /api/profile/avatar` exige un jeton JWT et ne modifie que le compte courant. Les champs sont optionnels pour permettre une mise à jour partielle :

```json
{
  "style": "silly",
  "color": "orange",
  "accessory": "hat"
}
```

La réponse retourne l’utilisateur complet avec son avatar. Les valeurs invalides retournent `422`, une modification vide retourne `400`, et un appel sans authentification retourne `401`.

La page `/dashboard/profil` permet de prévisualiser et d’enregistrer les choix. Le lien Profil de la navigation desktop et mobile y mène également.
