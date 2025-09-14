# Bot de Suivi des Annonces Économiques

Ce bot Telegram envoie des alertes et analyses des annonces économiques et leur impact sur le XAUUSD.

## Fonctionnalités

- Résumé quotidien à 6h (heure de Douala)
- Alertes 10 minutes avant les annonces importantes
- Notifications après publication avec impact sur XAUUSD
- Récapitulatif quotidien à 19h
- Commandes interactives via Telegram

## Installation

1. Cloner le dépôt
2. Installer les dépendances: `pip install -r requirements.txt`
3. Configurer les variables d'environnement dans un fichier `.env`
4. Exécuter: `python app.py`

## Déploiement sur Render

1. Créer un compte sur [Render](https://render.com)
2. Connecter votre dépôt GitHub
3. Créer un nouveau "Web Service"
4. Configurer les variables d'environnement dans le dashboard Render
5. Déployer

## Variables d'Environnement

- `TELEGRAM_BOT_TOKEN`: Token du bot Telegram (obtenu via @BotFather)
- `ECONOMIC_API_KEY`: Clé API pour les données économiques (EODHD)
- `ECONOMIC_API_URL`: URL de l'API économique
- `DEBUG`: Mode debug (True/False)

## API Utilisée

Cette application utilise l'API Economic Events de [EODHD](https://eodhd.com/financial-apis/economic-events-data-api) pour récupérer les annonces économiques :cite[5].

## Timezone

L'application utilise la timezone Africa/Douala (UTC+1) :cite[4]:cite[9].