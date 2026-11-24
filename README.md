\# Portail Utilisateur — Projet Fil Rouge DevOps (Conteneurisation)



Application Web 3-tiers permettant à un utilisateur de \*\*créer un compte\*\*, de \*\*se connecter\*\* et de \*\*modifier son profil\*\*, orchestrée avec Docker Compose.



\## Architecture

\- \*\*Frontend\*\* : Nginx (`nginx:alpine`) servant l'interface web et proxifiant `/api/` vers le backend.

\- \*\*Backend\*\* : API Flask (`python:3.12-slim`) exposant `/api/register`, `/api/login` et `/api/profile/<id>`.

\- \*\*Base de données\*\* : MySQL 8.4 avec volume nommé `mysql\_data` pour la persistance des données.



\## Prérequis

\- Git

\- Docker et Docker Compose (`docker compose version`)



\## Configuration

1\. Copier le fichier d'exemple :

&#x20;  ```bash

&#x20;  cp .env.example .env

