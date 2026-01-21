import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

class Config:
    """Flask application configuration"""

    # Database
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{BASE_DIR}/database/orderapp.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Secret key for sessions
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

    # QRCode storage path
    QRCODE_FOLDER = BASE_DIR / 'qrcodes'

    # CORS settings
    CORS_ORIGINS = ['*']

    # Default business hours
    DEFAULT_MORNING_START = '10:00'
    DEFAULT_MORNING_END = '14:00'
    DEFAULT_EVENING_START = '17:00'
    DEFAULT_EVENING_END = '21:00'
