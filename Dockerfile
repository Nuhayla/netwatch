# --- Étape unique : image légère basée sur Python slim ---
FROM python:3.11-slim

LABEL maintainer="NetWatch Project"
LABEL description="Dashboard de surveillance réseau - Flask + Docker + AWS EC2"

# iputils-ping fournit la commande "ping" utilisée par app/monitor.py
# curl est utilisé par le HEALTHCHECK Docker ci-dessous
RUN apt-get update \
    && apt-get install -y --no-install-recommends iputils-ping curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /srv/netwatch

# On copie d'abord uniquement requirements.txt pour profiter du cache Docker :
# tant que les dépendances ne changent pas, cette étape n'est pas rejouée.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

# Utilisateur non-root pour limiter les risques de sécurité (bonne pratique)
RUN useradd --create-home --shell /bin/bash netwatch \
    && mkdir -p /data \
    && chown -R netwatch:netwatch /srv/netwatch /data
USER netwatch

ENV PYTHONUNBUFFERED=1
ENV DB_PATH=/data/netwatch.db

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Gunicorn : serveur WSGI de production (Flask dev server déconseillé en prod)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "60", "app.main:app"]
