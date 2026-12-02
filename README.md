# Portail Utilisateur — Projet Fil Rouge DevOps (Conteneurisation)

Application Web 3-tiers permettant à un utilisateur de **créer un compte**, de **se connecter** et de **modifier son profil**, orchestrée avec Docker Compose et automatisée via Jenkins.

## Architecture
- **Frontend** : Nginx (`nginx:alpine`) servant l'interface web et proxifiant `/api/` vers le backend.
- **Backend** : API Flask (`python:3.12-slim`) exposant `/api/register`, `/api/login` et `/api/profile/<id>`.
- **Base de données** : MySQL 8.4 avec volume nommé `mysql_data` pour la persistance des données.

## Prérequis
- Git
- Docker et Docker Compose (`docker compose version`)
- Instance Jenkins (pour l'exécution du pipeline CI/CD) et un compte Docker Hub

## Configuration
1. Copier le fichier d'exemple (en local) :
   ```bash
   cp .env.example .env
