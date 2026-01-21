from datetime import datetime
from . import db


class Table(db.Model):
    """Table model for restaurant tables"""

    __tablename__ = 'tables'

    id = db.Column(db.Integer, primary_key=True)
    table_number = db.Column(db.Integer, nullable=False, unique=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    orders = db.relationship('Order', backref='table', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'table_number': self.table_number,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
