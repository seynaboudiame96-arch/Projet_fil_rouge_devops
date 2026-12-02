# Preuves d'exécution du pipeline CI/CD Jenkins

## 1. Informations générales
- **Job Jenkins :** `Projet-Fil-Rouge-CICD`
- **Dépôt GitHub :** `https://github.com/seynaboudiame96-arch/projet_fil_rouge_devops.git`
- **Branche suivie :** `main`
- **Registre Docker Hub :** `seynabou002/fil-rouge-frontend` et `seynabou002/fil-rouge-backend`

---

## 2. Historique et récapitulatif des builds

| Build | Statut | Durée | Étape de blocage / Résultat | Observation |
| :--- | :--- | :--- | :--- | :--- |
| **#26** | ÉCHEC | `00:04` | Pipeline interrompu | Échec d'exécution avant finalisation du pipeline. |
| **#27** | ÉCHEC | `00:10` | `6. Envoyer vers Docker Hub` | Échec d'authentification Docker Hub (`non autorisé : nom d'utilisateur ou mot de passe incorrect`). |
| **#28** | ÉCHEC | `00:17` | `6. Envoyer vers Docker Hub` | Même erreur d'authentification avant régénération du Personal Access Token (PAT). |
| **#29** | SUCCÈS | `00:24` | Pipeline complet exécuté | Régénération du PAT Docker Hub (`jeton-jenkins`) : push réussi des tags `:29` et `:latest`. |
| **#30** | SUCCÈS | `01:02` | Pipeline complet exécuté | Validation complète de bout en bout (build, déploiement Compose, smoke tests, push `:30` et `:latest`, nettoyage). |

---

## 3. Étapes observées sur les builds réussis (#29 et #30)

1. **Checkout (`1. Checkout`)** : Récupération du code source et du `Jenkinsfile` depuis la branche `main`.
2. **Préparation configuration (`2. Préparation configuration`)** : Injection sécurisée du fichier `.env` via le credential Jenkins `fil-rouge-env` (`withCredentials`, valeurs masquées dans les logs).
3. **Build des images (`3. Build des images`)** : Construction des images Docker frontend (Nginx) et backend (Flask/Python) taguées avec le numéro de build et `latest`.
4. **Déploiement Compose (`4. Déploiement Compose`)** : Démarrage de la stack (`db`, `backend`, `frontend`) via `docker-compose -f compose.yaml up -d --build` et attente de l'état sain (`Healthy`) de la base MySQL.
5. **Smoke tests (`5. Smoke tests`)** : Vérification de la disponibilité des services après démarrage (`curl -fsS`).
6. **Push Docker Hub (`6. Push Docker Hub`)** : Authentification via `dockerhub-creds` et publication des images sur Docker Hub.
7. **Post-actions (`Declarative: Post Actions`)** : Déconnexion de Docker Hub (`docker logout`), suppression du fichier `.env` temporaire (`rm -f .env`) et notification dans la console.

---

## 4. Artefacts et URLs de validation

### Images et tags publiés sur Docker Hub
- `seynabou002/fil-rouge-frontend:29` et `seynabou002/fil-rouge-frontend:latest`
- `seynabou002/fil-rouge-frontend:30` et `seynabou002/fil-rouge-frontend:latest`
- `seynabou002/fil-rouge-backend:29` et `seynabou002/fil-rouge-backend:latest`
- `seynabou002/fil-rouge-backend:30` et `seynabou002/fil-rouge-backend:latest`

### URLs de Smoke Test vérifiées
- **Frontend (Nginx) :** `http://host.docker.internal:8080/`
- **API Backend (Healthcheck) :** `http://host.docker.internal:5000/health`

---

## 5. Captures d'écran (expurgées)
- **Stage View / builds réussis :** `![Vue de scène succès](vue%20de%20sc%C3%A8ne%20-%20succ%C3%A8s.png)` et `![Build succès](build-success.png)`
- **Builds en échec :** `![Build échec](build-echec.png)`
