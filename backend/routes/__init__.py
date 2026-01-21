from flask import Blueprint

# Create blueprints
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')
pos_bp = Blueprint('pos', __name__, url_prefix='/api/pos')
customer_bp = Blueprint('customer', __name__, url_prefix='/api/customer')
employee_bp = Blueprint('employee', __name__, url_prefix='/api/employee')

# Import routes to register them
from . import auth, admin, pos, customer, employee
