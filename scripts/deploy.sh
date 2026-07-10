#!/usr/bin/env bash
#
# Script de déploiement manuel de NetWatch sur une instance EC2.
# À utiliser en complément (ou en remplacement ponctuel) du pipeline CD
# automatique, par exemple lors de la toute première installation.
#
# Usage : ./scripts/deploy.sh

set -euo pipefail

echo "=== Déploiement de NetWatch ==="

if [ ! -f ".env" ]; then
    echo "Fichier .env introuvable. Copie depuis .env.example..."
    cp .env.example .env
    echo "Pensez à éditer .env avec vos propres valeurs avant de continuer."
fi

echo "--> Récupération des dernières images Docker..."
docker compose -f docker-compose.prod.yml pull

echo "--> Redémarrage des conteneurs..."
docker compose -f docker-compose.prod.yml up -d --remove-orphans

echo "--> Nettoyage des anciennes images inutilisées..."
docker image prune -f

echo "--> État des conteneurs :"
docker compose -f docker-compose.prod.yml ps

echo "=== Déploiement terminé avec succès ==="
