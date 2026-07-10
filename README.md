# 🛰️ NetWatch — Dashboard de Surveillance Réseau (Cloud & DevOps)

[![CI](https://github.com/VOTRE_USER/netwatch/actions/workflows/ci.yml/badge.svg)](https://github.com/VOTRE_USER/netwatch/actions/workflows/ci.yml)
[![CD](https://github.com/VOTRE_USER/netwatch/actions/workflows/cd.yml/badge.svg)](https://github.com/VOTRE_USER/netwatch/actions/workflows/cd.yml)
![Docker](https://img.shields.io/badge/Docker-ready-blue?logo=docker)
![AWS](https://img.shields.io/badge/AWS-EC2%20Free%20Tier-orange?logo=amazon-aws)
![License](https://img.shields.io/badge/license-MIT-green)

**NetWatch** est une application web qui surveille en temps réel la disponibilité et la latence
de plusieurs hôtes réseau (adresses IP, domaines, sites web) et affiche les résultats sur un
dashboard interactif. Le projet illustre un cycle complet **Dev → Build → Test → Déploiement**
sur le Cloud, avec Docker et un pipeline CI/CD automatisé via GitHub Actions.

> Projet réalisé dans le cadre d'un portfolio étudiant en Génie Réseaux et Télécommunications,
> orienté Cloud Computing / DevOps / Administration Système.

---

## 📸 Aperçu

*(Ajoutez ici une capture d'écran du dashboard une fois déployé — voir section [Captures d'écran](#-captures-décran-à-réaliser))*

```
[ Capture : dashboard.png ]
```

---

## 🎯 Pourquoi ce projet ?

En tant qu'étudiant(e) en réseaux, surveiller la disponibilité d'hôtes (ping, latence, uptime)
est un cas d'usage concret et parlant. Ce projet permet de démontrer, sur un exemple réaliste :

- La conteneurisation d'une application avec **Docker** et **Docker Compose**.
- La mise en place d'un **pipeline CI/CD** complet avec **GitHub Actions**.
- Le déploiement sur une infrastructure Cloud réelle (**AWS EC2**, Free Tier).
- Les bonnes pratiques **DevOps** : tests automatisés, secrets, reverse proxy, healthchecks.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    subgraph GitHub
        A[Push sur main] --> B[GitHub Actions: CI]
        B -->|tests OK| C[GitHub Actions: CD]
        C --> D[Build image Docker]
        D --> E[Push vers Docker Hub]
        E --> F[SSH vers EC2]
    end

    subgraph AWS_EC2["AWS EC2 (Free Tier - Ubuntu)"]
        F --> G[docker compose pull & up -d]
        G --> H[Conteneur Nginx :80]
        H --> I[Conteneur NetWatch Flask :5000]
        I --> J[(SQLite - volume Docker)]
        I -.ping / http.-> K[Internet: 8.8.8.8, 1.1.1.1, sites web...]
    end

    U[Utilisateur / Navigateur] -->|HTTP| H
```

**Flux de données :**
1. Un thread d'arrière-plan dans le conteneur Flask exécute des vérifications réseau
   (`ping` ICMP ou requête HTTP) toutes les X secondes.
2. Chaque résultat (statut + latence) est stocké dans une base **SQLite** persistée
   via un volume Docker.
3. Le dashboard web (Flask + Chart.js) affiche l'état actuel et l'historique de latence.
4. **Nginx** agit en reverse proxy devant l'application, exposé sur le port 80.
5. Tout le cycle de build/test/déploiement est automatisé par **GitHub Actions**.

---

## 📂 Arborescence du projet

```
netwatch/
├── .github/
│   └── workflows/
│       ├── ci.yml                 # Lint + tests automatiques
│       └── cd.yml                 # Build image + push Docker Hub + déploiement EC2
├── app/
│   ├── __init__.py
│   ├── config.py                  # Configuration centralisée (env vars)
│   ├── models.py                  # Modèle SQLAlchemy (résultats de vérification)
│   ├── monitor.py                 # Logique de ping / vérification HTTP
│   ├── main.py                    # Application Flask + thread de surveillance
│   ├── static/css/style.css
│   └── templates/
│       ├── base.html
│       └── dashboard.html
├── tests/
│   ├── __init__.py
│   └── test_monitor.py            # Tests unitaires (pytest)
├── nginx/
│   └── nginx.conf                 # Reverse proxy vers le conteneur Flask
├── scripts/
│   └── deploy.sh                  # Script de déploiement manuel sur EC2
├── docs/                          # Schémas / captures d'écran
├── Dockerfile
├── docker-compose.yml             # Usage local (build depuis le Dockerfile)
├── docker-compose.prod.yml        # Usage EC2 (image publiée par la CI/CD)
├── requirements.txt
├── requirements-dev.txt
├── setup.cfg                      # Configuration flake8
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

---

## 🧰 Stack technique

| Composant          | Technologie                          |
|---------------------|---------------------------------------|
| Backend             | Python 3.11, Flask, SQLAlchemy        |
| Frontend            | HTML/CSS, Chart.js                    |
| Base de données     | SQLite (fichier persistant)           |
| Serveur WSGI        | Gunicorn                               |
| Reverse proxy       | Nginx                                  |
| Conteneurisation    | Docker, Docker Compose                |
| CI/CD               | GitHub Actions                         |
| Registre d'images   | Docker Hub                             |
| Hébergement Cloud   | AWS EC2 (Free Tier, Ubuntu 22.04)      |
| Tests               | Pytest, Flake8                        |

---

## 🚀 Démarrage en local

### Prérequis
- [Docker](https://docs.docker.com/get-docker/) et Docker Compose installés
- Git

### Étapes

```bash
# 1. Cloner le dépôt
git clone https://github.com/VOTRE_USER/netwatch.git
cd netwatch

# 2. Créer le fichier de configuration
cp .env.example .env
# Éditez .env si vous souhaitez surveiller d'autres hôtes

# 3. Lancer l'application avec Docker Compose
docker compose up -d --build

# 4. Vérifier que les conteneurs tournent
docker compose ps

# 5. Ouvrir le dashboard dans le navigateur
# http://localhost
```

Pour arrêter l'application :
```bash
docker compose down
```

Pour consulter les logs en direct :
```bash
docker compose logs -f netwatch
```

### Lancer les tests localement (sans Docker)

```bash
python3 -m venv venv
source venv/bin/activate          # sous Linux/Mac
pip install -r requirements-dev.txt
pytest -v
flake8 app tests
```

---

## ☁️ Déploiement sur AWS EC2 (Free Tier) — Guide pas à pas

### Étape 1 — Créer un compte AWS Free Tier
1. Rendez-vous sur [aws.amazon.com/free](https://aws.amazon.com/free) et créez un compte.
2. La Free Tier inclut 750h/mois d'instance `t2.micro` ou `t3.micro` pendant 12 mois : largement
   suffisant pour ce projet, à condition de bien surveiller sa consommation.

### Étape 2 — Lancer une instance EC2
1. Dans la console AWS, allez dans **EC2 → Instances → Lancer une instance**.
2. Nom : `netwatch-server`.
3. AMI : **Ubuntu Server 22.04 LTS (Free tier eligible)**.
4. Type d'instance : **t2.micro** (ou t3.micro selon la région).
5. Créez une nouvelle **paire de clés** (`.pem`), téléchargez-la et gardez-la précieusement
   (elle ne sera plus jamais téléchargeable).
6. **Groupe de sécurité** — autorisez uniquement :
   - Port **22** (SSH) — idéalement restreint à votre IP publique uniquement.
   - Port **80** (HTTP) — ouvert à `0.0.0.0/0` pour l'accès au dashboard.
7. Stockage : 8 Go (par défaut, gratuit).
8. Lancez l'instance.

### Étape 3 — Se connecter en SSH à l'instance

```bash
chmod 400 netwatch-key.pem
ssh -i netwatch-key.pem ubuntu@<IP_PUBLIQUE_EC2>
```

### Étape 4 — Installer Docker et Docker Compose sur l'EC2

```bash
# Mettre à jour le système
sudo apt-get update && sudo apt-get upgrade -y

# Installer Docker (script officiel)
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Ajouter l'utilisateur ubuntu au groupe docker (évite d'utiliser sudo à chaque commande)
sudo usermod -aG docker ubuntu
newgrp docker

# Vérifier l'installation
docker --version
docker compose version
```

> ⚠️ Après `usermod`, déconnectez-vous et reconnectez-vous en SSH pour que le changement de
> groupe soit bien pris en compte.

### Étape 5 — Préparer le dossier de déploiement sur l'EC2

```bash
mkdir -p ~/netwatch/nginx
cd ~/netwatch
```

Créez-y les fichiers nécessaires **au déploiement** (pas tout le dépôt, juste ce qui est
utilisé en production) : `docker-compose.prod.yml`, `nginx/nginx.conf`, et `.env`.
La façon la plus simple est de cloner le dépôt complet :

```bash
git clone https://github.com/VOTRE_USER/netwatch.git ~/netwatch
cd ~/netwatch
cp .env.example .env
nano .env   # ajustez les hôtes à surveiller
```

### Étape 6 — Premier déploiement manuel

```bash
export DOCKERHUB_USERNAME=votre_pseudo_dockerhub
docker compose -f docker-compose.prod.yml pull
docker compose -f docker-compose.prod.yml up -d
```

Ouvrez `http://<IP_PUBLIQUE_EC2>` dans votre navigateur : le dashboard doit s'afficher.

### Étape 7 — Configurer les secrets GitHub Actions (pour le déploiement automatique)

Dans votre dépôt GitHub : **Settings → Secrets and variables → Actions → New repository secret**.
Ajoutez les secrets suivants :

| Nom du secret         | Valeur                                                         |
|------------------------|------------------------------------------------------------------|
| `DOCKERHUB_USERNAME`   | Votre nom d'utilisateur Docker Hub                               |
| `DOCKERHUB_TOKEN`      | Un [Access Token](https://hub.docker.com/settings/security) Docker Hub (pas votre mot de passe) |
| `EC2_HOST`             | L'adresse IP publique (ou DNS) de votre instance EC2              |
| `EC2_USERNAME`         | `ubuntu`                                                          |
| `EC2_SSH_KEY`          | Le contenu **complet** de votre fichier `.pem` (clé privée)       |

> 🔒 Ces secrets sont chiffrés par GitHub et ne sont jamais visibles dans les logs.

### Étape 8 — Déclencher le pipeline CI/CD

Chaque `git push` sur la branche `main` déclenche automatiquement :
1. **CI** : lint (`flake8`) + tests (`pytest`) + build de test de l'image.
2. **CD** (si CI réussit) : build de l'image finale → push sur Docker Hub → connexion SSH
   à l'EC2 → `docker compose pull && up -d`.

```bash
git add .
git commit -m "feat: mise à jour du dashboard"
git push origin main
```

Suivez l'exécution dans l'onglet **Actions** de votre dépôt GitHub.

---

## 🔐 Bonnes pratiques de sécurité appliquées

- **Aucun secret dans le code** : identifiants Docker Hub et clé SSH stockés uniquement dans
  les *GitHub Secrets*, jamais commités (`.env` est dans `.gitignore`).
- **Utilisateur non-root dans le conteneur** : le `Dockerfile` crée un utilisateur `netwatch`
  dédié plutôt que d'exécuter l'application en `root`.
- **Principe du moindre privilège sur AWS** : le groupe de sécurité EC2 n'ouvre que les ports
  strictement nécessaires (22 pour l'administration, 80 pour le service), idéalement le port 22
  restreint à une IP fixe.
- **Image de base minimale** : `python:3.11-slim` réduit la surface d'attaque par rapport à une
  image complète.
- **HEALTHCHECK Docker** : détecte automatiquement un conteneur défaillant.
- **Authentification par clé SSH** (jamais par mot de passe) pour l'accès à l'EC2.
- **Token Docker Hub à portée limitée** plutôt que le mot de passe du compte.
- **Séparation dev/prod** : `docker-compose.yml` (build local) vs `docker-compose.prod.yml`
  (image versionnée et immuable), pour ne jamais déployer un code non testé.
- **Mise à jour régulière** recommandée : `sudo apt-get update && sudo apt-get upgrade` sur l'EC2
  et reconstruction périodique de l'image pour intégrer les correctifs de sécurité.

---

## 🧪 Pipeline CI/CD — détail

```mermaid
sequenceDiagram
    participant Dev as Développeur
    participant GH as GitHub
    participant CI as Workflow CI
    participant CD as Workflow CD
    participant DH as Docker Hub
    participant EC2 as AWS EC2

    Dev->>GH: git push origin main
    GH->>CI: Déclenche ci.yml
    CI->>CI: flake8 + pytest + docker build (test)
    CI-->>GH: Statut succès/échec
    GH->>CD: Déclenche cd.yml (si CI = succès)
    CD->>DH: docker push netwatch:latest
    CD->>EC2: SSH + docker compose pull/up -d
    EC2-->>Dev: Application mise à jour et accessible
```

---

## 🖼️ Captures d'écran à réaliser

Pour enrichir ce README et votre portfolio, pensez à ajouter (dans `docs/`) :

1. Le dashboard NetWatch affichant plusieurs hôtes "UP" avec leurs latences.
2. Le graphique d'historique de latence (Chart.js) avec plusieurs points de données.
3. La console AWS EC2 montrant l'instance en cours d'exécution.
4. Le groupe de sécurité EC2 avec les règles entrantes configurées.
5. L'onglet GitHub Actions montrant un run réussi du workflow CI.
6. L'onglet GitHub Actions montrant un run réussi du workflow CD.
7. Le terminal SSH avec `docker compose ps` affichant les conteneurs `Up`.
8. La page Docker Hub montrant l'image `netwatch` publiée avec ses tags.
9. Le terminal exécutant `pytest -v` avec tous les tests en vert.
10. La configuration des secrets GitHub (noms visibles, valeurs masquées).

---

## 🎓 Compétences acquises

- Conception d'une application Python/Flask avec architecture modulaire.
- Écriture de tests unitaires avec mocks (`pytest`, `unittest.mock`).
- Conteneurisation d'une application multi-services avec **Docker** et **Docker Compose**.
- Rédaction de **Dockerfile** optimisés (cache de build, utilisateur non-root, healthcheck).
- Mise en place d'un reverse proxy **Nginx**.
- Création de pipelines **CI/CD** avec **GitHub Actions** (jobs, secrets, déclencheurs conditionnels).
- Gestion sécurisée de secrets et de clés SSH dans un contexte d'automatisation.
- Provisionnement et administration d'une machine virtuelle **AWS EC2** sous Linux (Ubuntu).
- Configuration de groupes de sécurité et notions de base de sécurité réseau Cloud.
- Utilisation de **Git/GitHub** en flux de travail professionnel (branches, commits, Actions).
- Documentation technique claire et structurée (README, schémas d'architecture Mermaid).

---

## 🔭 Améliorations futures

- [ ] Ajouter **HTTPS** via un nom de domaine + Let's Encrypt (Certbot) devant Nginx.
- [ ] Remplacer SQLite par **PostgreSQL** (RDS Free Tier) pour la scalabilité.
- [ ] Ajouter des **alertes** (email/Slack/Telegram) quand un hôte passe en statut "down".
- [ ] Ajouter un **load balancer AWS (ALB)** et une **Auto Scaling Group** pour la haute disponibilité.
- [ ] Migrer l'infrastructure en **Infrastructure as Code** avec Terraform (au lieu d'une création manuelle de l'EC2).
- [ ] Ajouter un environnement de **staging** distinct de la production dans le pipeline CD.
- [ ] Ajouter des tests d'intégration Flask (`pytest` + client de test Flask) en plus des tests unitaires.
- [ ] Ajouter un tableau de bord de métriques système (CPU/RAM) avec **Prometheus + Grafana**.
- [ ] Ajouter l'authentification sur le dashboard (actuellement public).
- [ ] Publier l'image sur **Amazon ECR** en plus de/à la place de Docker Hub.

---

## 📄 Licence

Ce projet est distribué sous licence [MIT](LICENSE).

---

## 👤 Auteur

Projet réalisé par **[Votre Nom]**, étudiant(e) en Génie Réseaux et Télécommunications,
dans le cadre de la constitution d'un portfolio Cloud / DevOps.

- LinkedIn : [votre profil]
- GitHub : [votre profil]
