"""
Point d'entrée de l'application NetWatch.

Architecture :
  - Un thread d'arrière-plan (daemon) exécute les vérifications réseau
    toutes les `CHECK_INTERVAL` secondes et enregistre les résultats en base.
  - Flask expose un dashboard HTML et une API JSON pour consulter l'état
    actuel et l'historique de chaque hôte surveillé.
"""

import logging
import os
import threading
import time
from datetime import datetime

from flask import Flask, jsonify, render_template

from app.config import Config
from app.models import db, CheckResult
from app.monitor import check_target

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("netwatch")


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    os.makedirs(os.path.dirname(Config.DB_PATH), exist_ok=True)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{Config.DB_PATH}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    with app.app_context():
        db.create_all()

    register_routes(app)
    start_background_monitor(app)

    return app


def run_check_cycle(app):
    """Exécute un cycle complet de vérification pour tous les hôtes configurés."""
    with app.app_context():
        for host in Config.HOSTS:
            status, latency = check_target(
                host,
                ping_timeout=Config.PING_TIMEOUT,
                http_timeout=Config.HTTP_TIMEOUT,
            )
            result = CheckResult(
                host=host,
                status=status,
                latency_ms=latency,
                checked_at=datetime.utcnow(),
            )
            db.session.add(result)
            logger.info("Vérification %s -> %s (%s ms)", host, status, latency)

        db.session.commit()
        prune_old_results()


def prune_old_results():
    """Conserve uniquement les N derniers résultats par hôte pour limiter la taille de la base."""
    for host in Config.HOSTS:
        ids_to_keep = (
            db.session.query(CheckResult.id)
            .filter_by(host=host)
            .order_by(CheckResult.checked_at.desc())
            .limit(Config.HISTORY_LIMIT)
            .subquery()
        )
        db.session.query(CheckResult).filter(
            CheckResult.host == host,
            ~CheckResult.id.in_(ids_to_keep),
        ).delete(synchronize_session=False)
    db.session.commit()


def background_loop(app):
    logger.info("Démarrage du thread de surveillance (intervalle=%ss)", Config.CHECK_INTERVAL)
    while True:
        try:
            run_check_cycle(app)
        except Exception:
            logger.exception("Erreur pendant le cycle de vérification")
        time.sleep(Config.CHECK_INTERVAL)


def start_background_monitor(app):
    # Évite de lancer deux threads en mode debug (reloader Flask)
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true" or not app.debug:
        thread = threading.Thread(target=background_loop, args=(app,), daemon=True)
        thread.start()


def register_routes(app):

    @app.route("/")
    def dashboard():
        latest_by_host = {}
        history_by_host = {}
        for host in Config.HOSTS:
            rows = (
                CheckResult.query.filter_by(host=host)
                .order_by(CheckResult.checked_at.desc())
                .limit(Config.HISTORY_LIMIT)
                .all()
            )
            history_by_host[host] = [r.to_dict() for r in reversed(rows)]
            latest_by_host[host] = rows[0].to_dict() if rows else None

        return render_template(
            "dashboard.html",
            hosts=Config.HOSTS,
            latest=latest_by_host,
            history=history_by_host,
            interval=Config.CHECK_INTERVAL,
        )

    @app.route("/api/status")
    def api_status():
        data = {}
        for host in Config.HOSTS:
            row = (
                CheckResult.query.filter_by(host=host)
                .order_by(CheckResult.checked_at.desc())
                .first()
            )
            data[host] = row.to_dict() if row else None
        return jsonify(data)

    @app.route("/health")
    def health():
        # Utilisé par Docker HEALTHCHECK et par un futur load balancer
        return jsonify({"status": "healthy"}), 200


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
