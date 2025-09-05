from flask import Flask
from config import Config
from extensions import db, mail, login_manager
from routes.api import api_bp
from routes.auth import auth_bp
from routes.buyer import buyer_bp
from routes.seller import seller_bp
from routes.dashboard import dashboard_bp
import logging

logging.basicConfig(level=logging.DEBUG)


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config['SQLALCHEMY_DATABASE_URI'] = "postgresql://postgres:yourpassword@localhost/notifydb"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.secret_key = "supersecret"

    @app.route('/')
    def index():
        return "Welcome to Push Notify! 🚀 Go to /auth/login or /auth/register/buyer"


    # Initialize extensions
    db.init_app(app)
    mail.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    # Import models after db is initialized
    from models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Create database tables if not exist
    with app.app_context():
        db.create_all()

    # Register blueprints
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(buyer_bp, url_prefix='/buyer')
    app.register_blueprint(seller_bp, url_prefix='/seller')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
