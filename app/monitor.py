"""
Logique de surveillance réseau de NetWatch.

Deux types de cibles sont supportées :
  - une adresse IP ou un nom d'hôte  -> vérification par ICMP ping
  - une URL http:// ou https://      -> vérification par requête HTTP GET

Ce module est volontairement découplé de Flask afin de pouvoir être testé
unitairement sans dépendance à l'application web (voir tests/test_monitor.py).
"""

import re
import subprocess
import time
import logging

import requests

logger = logging.getLogger("netwatch.monitor")

# Regex utilisée pour extraire le temps de réponse de la sortie de la
# commande "ping" sous Linux, ex : "time=13.4 ms"
PING_TIME_REGEX = re.compile(r"time[=<]([\d.]+)\s*ms")


def is_url(target: str) -> bool:
    """Retourne True si la cible est une URL http/https, False sinon."""
    return target.startswith("http://") or target.startswith("https://")


def parse_ping_output(output: str):
    """
    Extrait la latence (en ms) de la sortie texte de la commande ping.
    Retourne un float, ou None si aucune correspondance n'est trouvée.
    Fonction pure et testable indépendamment du système.
    """
    match = PING_TIME_REGEX.search(output)
    if match:
        return float(match.group(1))
    return None


def check_ping(host: str, timeout: int = 2):
    """
    Envoie un unique paquet ICMP à `host` avec un délai maximum `timeout`.
    Retourne un tuple (status, latency_ms) où status vaut "up" ou "down".
    """
    try:
        result = subprocess.run(
            ["ping", "-c", "1", "-W", str(timeout), host],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout + 2,
            text=True,
        )
        if result.returncode == 0:
            latency = parse_ping_output(result.stdout)
            return "up", latency
        return "down", None
    except (subprocess.TimeoutExpired, OSError) as exc:
        logger.warning("Ping échoué pour %s : %s", host, exc)
        return "down", None


def check_http(url: str, timeout: int = 5):
    """
    Effectue une requête HTTP GET sur `url` et mesure le temps de réponse.
    Retourne un tuple (status, latency_ms).
    """
    start = time.perf_counter()
    try:
        response = requests.get(url, timeout=timeout)
        elapsed_ms = (time.perf_counter() - start) * 1000
        if response.status_code < 500:
            return "up", round(elapsed_ms, 2)
        return "down", None
    except requests.RequestException as exc:
        logger.warning("Requête HTTP échouée pour %s : %s", url, exc)
        return "down", None


def check_target(target: str, ping_timeout: int = 2, http_timeout: int = 5):
    """
    Point d'entrée unique : choisit automatiquement la méthode de
    vérification (ping ou HTTP) selon le format de la cible.
    """
    if is_url(target):
        return check_http(target, timeout=http_timeout)
    return check_ping(target, timeout=ping_timeout)
