from datetime import datetime, date
from . import db


class Attendance(db.Model):
    """Attendance record model for clock in/out"""

    __tablename__ = 'attendances'

    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    clock_in = db.Column(db.DateTime, nullable=True)
    clock_out = db.Column(db.DateTime, nullable=True)
    date = db.Column(db.Date, default=date.today)

    def to_dict(self):
        hours_worked = None
        if self.clock_in and self.clock_out:
            delta = self.clock_out - self.clock_in
            hours_worked = round(delta.total_seconds() / 3600, 2)

        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'employee_name': self.employee.name if self.employee else None,
            'clock_in': self.clock_in.isoformat() if self.clock_in else None,
            'clock_out': self.clock_out.isoformat() if self.clock_out else None,
            'date': self.date.isoformat() if self.date else None,
            'hours_worked': hours_worked
        }
