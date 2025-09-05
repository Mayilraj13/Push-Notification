import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key'
    SQLALCHEMY_DATABASE_URI = "postgresql+psycopg2://postgres:newpassword@localhost:5432/user_registration_db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME='raj1314@gmail.com'
    MAIL_PASSWORD = 'Raj@1314'
    MAIL_DEFAULT_SENDER = 'no-reply@yourapp.com'