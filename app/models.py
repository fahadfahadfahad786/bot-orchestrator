from app import db
from datetime import datetime
import json


class Bot(db.Model):
    __tablename__ = 'bots'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    workflow_type = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='idle')
    config = db.Column(db.Text, nullable=False, default='{}')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    results = db.relationship('Result', backref='bot', lazy=True, cascade='all, delete-orphan')
    logs = db.relationship('WorkflowLog', backref='bot', lazy=True, cascade='all, delete-orphan')

    def get_config(self):
        try:
            return json.loads(self.config)
        except Exception:
            return {}

    def set_config(self, config_dict):
        self.config = json.dumps(config_dict)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'workflow_type': self.workflow_type,
            'status': self.status,
            'config': self.get_config(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'results_count': len(self.results),
        }


class Result(db.Model):
    __tablename__ = 'results'

    id = db.Column(db.Integer, primary_key=True)
    bot_id = db.Column(db.Integer, db.ForeignKey('bots.id'), nullable=False)
    business_data = db.Column(db.Text, nullable=False)
    scraped_at = db.Column(db.DateTime, default=datetime.utcnow)

    def get_business_data(self):
        try:
            return json.loads(self.business_data)
        except Exception:
            return {}

    def to_dict(self):
        data = self.get_business_data()
        return {
            'id': self.id,
            'bot_id': self.bot_id,
            **data,
            'scraped_at': self.scraped_at.isoformat() if self.scraped_at else None,
        }


class WorkflowLog(db.Model):
    __tablename__ = 'workflow_logs'

    id = db.Column(db.Integer, primary_key=True)
    bot_id = db.Column(db.Integer, db.ForeignKey('bots.id'), nullable=False)
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'bot_id': self.bot_id,
            'action': self.action,
            'details': self.details,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
        }
