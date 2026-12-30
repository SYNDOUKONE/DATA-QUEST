# Freemium & subscriptions — Phase 5

## Modèles

- `SubscriptionPlan` : prix, devise, intervalle, fonctionnalités et quotas IA configurables.
- `UserSubscription` : statut, période courante, annulation et expiration.
- `Payment` : historique des paiements et identifiants provider.

Les plans Free et Premium sont insérés idempotamment au démarrage. Les prix, la devise et les quotas Premium sont configurés par variables d’environnement dans `.env`.

## Workflow

1. L’utilisateur consulte les plans et son statut dans `/dashboard/premium`.
2. Le checkout crée un paiement `pending` et retourne l’URL du provider.
3. **Aucun Premium n’est accordé à ce stade.**
4. Le provider confirme le paiement via `handle_payment_notification`.
5. Le service vérifie le statut auprès du provider, puis active l’abonnement et lie le paiement.
6. Les quotas IA Premium sont lus depuis le plan actif côté backend.
7. L’annulation est effective au prochain renouvellement ; une période expirée repasse automatiquement en Free.

## Provider de paiement

`PaymentProvider` est une interface indépendante du fournisseur. `HTTPPaymentProvider` peut être configuré avec :

```bash
PAYMENT_API_BASE_URL=https://payments.example
PAYMENT_API_KEY=your-server-side-key
PAYMENT_PROVIDER_NAME=custom
```

Sans configuration, le checkout retourne `503`. Les clés restent côté serveur. Aucun paiement de test ou succès simulé n’est exposé dans l’API publique.

## Endpoints

| Méthode | Endpoint | Fonction |
| --- | --- | --- |
| GET | `/api/subscriptions/plans` | Lister les plans actifs |
| GET | `/api/subscriptions/status` | Statut, fonctionnalités et historique |
| POST | `/api/subscriptions/checkout` | Créer un checkout pending |
| POST | `/api/subscriptions/cancel` | Annuler au prochain renouvellement |
| POST | `/api/subscriptions/resume` | Réactiver le renouvellement |

Les URLs de retour sont validées contre `CORS_ORIGINS` pour éviter les redirections arbitraires.
