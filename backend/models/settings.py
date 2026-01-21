from datetime import datetime
from . import db
import json


class Settings(db.Model):
    """System settings model (key-value store)"""

    __tablename__ = 'settings'

    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text, nullable=True)

    @classmethod
    def get(cls, key, default=None):
        """Get a setting value by key"""
        setting = cls.query.filter_by(key=key).first()
        return setting.value if setting else default

    @classmethod
    def set(cls, key, value):
        """Set a setting value"""
        setting = cls.query.filter_by(key=key).first()
        if setting:
            setting.value = value
        else:
            setting = cls(key=key, value=value)
            db.session.add(setting)
        db.session.commit()
        return setting

    def to_dict(self):
        return {
            'id': self.id,
            'key': self.key,
            'value': self.value
        }


class BusinessHours(db.Model):
    """Business hours configuration"""

    __tablename__ = 'business_hours'

    id = db.Column(db.Integer, primary_key=True)
    morning_start = db.Column(db.String(5), default='10:00')
    morning_end = db.Column(db.String(5), default='14:00')
    evening_start = db.Column(db.String(5), default='17:00')
    evening_end = db.Column(db.String(5), default='21:00')
    closed_dates = db.Column(db.Text, default='[]')  # JSON array of dates

    def get_closed_dates(self):
        """Parse closed dates from JSON"""
        try:
            return json.loads(self.closed_dates or '[]')
        except json.JSONDecodeError:
            return []

    def set_closed_dates(self, dates):
        """Set closed dates as JSON"""
        self.closed_dates = json.dumps(dates)

    def to_dict(self):
        return {
            'id': self.id,
            'morning_start': self.morning_start,
            'morning_end': self.morning_end,
            'evening_start': self.evening_start,
            'evening_end': self.evening_end,
            'closed_dates': self.get_closed_dates()
        }
