# Profils et avatars DATA QUEST

Chaque compte possède un avatar original persisté dans `users.avatar`. Aucun avatar n’est stocké uniquement dans le navigateur.

## Personnalisation

- Styles : `funny` (Drôle), `serious` (Sérieux), `silly` (Rigolo).
- Visages : `smile` (Sourire), `neutral` (Neutre), `wink` (Clin d’œil), `surprised` (Surpris), `sleepy` (Somnolent) et `cool` (Cool).
- Couleurs : violet, bleu, vert, orange, rose, rouge, cyan, jaune et ardoise.
- Accessoires : aucun, lunettes, chapeau, casque, couronne, écharpe, sac à dos ou étoile.
- Valeur initiale : Drôle, sourire, violet, sans accessoire.
- La page propose aussi un avatar aléatoire (« Avatar surprise ») et une réinitialisation aux valeurs par défaut.

Les avatars sont dessinés en SVG original dans `frontend/components/user-avatar.tsx`, sans image externe ni dépendance supplémentaire.

## Langue

Chaque compte possède une préférence `language` (`fr` par défaut ou `en`). `PATCH /api/profile/language` met à jour cette préférence. Le sélecteur FR/EN de la navigation et les APIs de learning retournent alors les intitulés et contenus traduits, avec repli sur le français.

## API

`PATCH /api/profile/avatar` exige un jeton JWT et ne modifie que le compte courant. Les champs sont optionnels pour permettre une mise à jour partielle :

```json
{
  "style": "silly",
  "face": "cool",
  "color": "orange",
  "accessory": "hat"
}
```

La réponse retourne l’utilisateur complet avec son avatar. Les valeurs invalides retournent `422`, une modification vide retourne `400`, et un appel sans authentification retourne `401`.

La page `/dashboard/profil` permet de prévisualiser et d’enregistrer les choix. Les anciens avatars sans champ `face` sont lus avec `smile` et sont complétés par la migration `0010_avatar_faces.py`. Le lien Profil de la navigation desktop et mobile y mène également.
