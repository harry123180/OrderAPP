from datetime import datetime, date
from . import db


class Schedule(db.Model):
    """Schedule model for employee shifts"""

    __tablename__ = 'schedules'

    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    shift = db.Column(db.String(20), nullable=False)  # 'morning' or 'evening'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'employee_name': self.employee.name if self.employee else None,
            'date': self.date.isoformat() if self.date else None,
            'shift': self.shift,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
