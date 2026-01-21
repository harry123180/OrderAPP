from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .employee import Employee
from .table import Table
from .menu import MenuItem
from .order import Order, OrderItem
from .attendance import Attendance
from .schedule import Schedule
from .settings import Settings, BusinessHours

__all__ = [
    'db',
    'Employee',
    'Table',
    'MenuItem',
    'Order',
    'OrderItem',
    'Attendance',
    'Schedule',
    'Settings',
    'BusinessHours'
]
