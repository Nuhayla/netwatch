"""
Modèles de données pour NetWatch, basés sur SQLAlchemy.
Chaque vérification réseau (ping ou HTTP) génère une ligne CheckResult.
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class CheckResult(db.Model):
    __tablename__ = "check_results"

    id = db.Column(db.Integer, primary_key=True)
    host = db.Column(db.String(255), nullable=False, index=True)
    status = db.Column(db.String(10), nullable=False)  # "up" ou "down"
    latency_ms = db.Column(db.Float, nullable=True)     # None si down
    checked_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "host": self.host,
            "status": self.status,
            "latency_ms": self.latency_ms,
            "checked_at": self.checked_at.strftime("%Y-%m-%d %H:%M:%S"),
        }
