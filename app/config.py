"""
Configuration centrale de l'application NetWatch.
Toutes les valeurs sont surchargeables via des variables d'environnement,
ce qui permet de garder le même code en développement, en conteneur Docker
et en production sur EC2 (principe du "12-factor app").
"""

import os


class Config:
    # Liste des hôtes à surveiller (IP, nom de domaine, ou URL http/https)
    # Exemple dans .env : HOSTS=8.8.8.8,1.1.1.1,https://www.google.com
    HOSTS = [h.strip() for h in os.getenv(
        "HOSTS",
        "8.8.8.8,1.1.1.1,https://www.google.com"
    ).split(",") if h.strip()]

    # Intervalle entre deux cycles de vérification (en secondes)
    CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "30"))

    # Nombre de résultats historiques conservés par hôte pour les graphiques
    HISTORY_LIMIT = int(os.getenv("HISTORY_LIMIT", "50"))

    # Emplacement de la base SQLite (montée en volume Docker pour persister)
    DB_PATH = os.getenv("DB_PATH", "/data/netwatch.db")

    # Clé secrète Flask (à changer en production via variable d'environnement)
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-key-change-me-in-production")

    # Timeout des vérifications réseau (en secondes)
    PING_TIMEOUT = int(os.getenv("PING_TIMEOUT", "2"))
    HTTP_TIMEOUT = int(os.getenv("HTTP_TIMEOUT", "5"))
