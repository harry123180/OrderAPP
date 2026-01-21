import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from flask import Flask, jsonify
from flask_cors import CORS
from backend.config import Config
from backend.models import db, Employee, BusinessHours
from backend.routes import auth_bp, admin_bp, pos_bp, customer_bp, employee_bp
from backend.utils.network import get_local_ip


def create_app():
    """Application factory"""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    CORS(app, supports_credentials=True, origins=Config.CORS_ORIGINS)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(pos_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(employee_bp)

    # Create database tables
    with app.app_context():
        # Ensure database directory exists
        db_path = Path(Config.SQLALCHEMY_DATABASE_URI.replace('sqlite:///', ''))
        db_path.parent.mkdir(parents=True, exist_ok=True)

        db.create_all()

        # Initialize default data if needed
        init_default_data()

    # Health check endpoint
    @app.route('/api/health')
    def health():
        return jsonify({
            'status': 'healthy',
            'server_ip': get_local_ip()
        })

    # Server info endpoint
    @app.route('/api/info')
    def info():
        return jsonify({
            'name': 'OrderApp POS System',
            'version': '1.0.0',
            'server_ip': get_local_ip()
        })

    return app


def init_default_data():
    """Initialize default data if not exists"""
    # Create default owner if no employees exist
    if Employee.query.count() == 0:
        owner = Employee(
            name='Owner',
            role='owner',
            hourly_wage=0
        )
        db.session.add(owner)

    # Create default business hours if not exists
    if BusinessHours.query.count() == 0:
        hours = BusinessHours(
            morning_start='10:00',
            morning_end='14:00',
            evening_start='17:00',
            evening_end='21:00'
        )
        db.session.add(hours)

    db.session.commit()


if __name__ == '__main__':
    app = create_app()
    local_ip = get_local_ip()

    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                    OrderApp POS System                       ║
╠══════════════════════════════════════════════════════════════╣
║  Backend server starting...                                  ║
║                                                              ║
║  Local:   http://127.0.0.1:5001                              ║
║  Network: http://{local_ip}:5001{' ' * (28 - len(local_ip))}║
║                                                              ║
║  API Documentation:                                          ║
║  - Auth:     /api/auth/*                                     ║
║  - Admin:    /api/admin/*                                    ║
║  - POS:      /api/pos/*                                      ║
║  - Customer: /api/customer/*                                 ║
║  - Employee: /api/employee/*                                 ║
╚══════════════════════════════════════════════════════════════╝
    """)

    app.run(host='0.0.0.0', port=5001, debug=True)
