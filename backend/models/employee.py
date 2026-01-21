from datetime import datetime
from . import db


class Employee(db.Model):
    """Employee model for staff and owner"""

    __tablename__ = 'employees'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), default='staff')  # 'owner' or 'staff'
    hourly_wage = db.Column(db.Float, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    attendances = db.relationship('Attendance', backref='employee', lazy=True)
    schedules = db.relationship('Schedule', backref='employee', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'role': self.role,
            'hourly_wage': self.hourly_wage,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
