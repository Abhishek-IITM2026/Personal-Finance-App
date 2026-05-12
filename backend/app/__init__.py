import os

from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_jwt_extended import JWTManager
try:
    from flask_security import Security, SQLAlchemyUserDatastore
except ImportError:  # Keeps local development friendly until requirements are installed.
    Security = None
    SQLAlchemyUserDatastore = None

db = SQLAlchemy()
jwt = JWTManager()
security = Security() if Security else None

def create_app():
    app = Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///finance.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "replace-this-secret-for-production")
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "replace-this-flask-secret")
    app.config["SECURITY_PASSWORD_SALT"] = os.getenv("SECURITY_PASSWORD_SALT", "finance-dashboard-salt")

    db.init_app(app)
    jwt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    from app.routes.auth_routes import auth_bp
    from app.routes.finance_routes import finance_bp
    from app.models.budget import Budget
    from app.models.goal import Goal
    from app.models.recurring_transaction import RecurringTransaction
    from app.models.user import Role, User

    if security and SQLAlchemyUserDatastore:
        user_datastore = SQLAlchemyUserDatastore(db, User, Role)
        security.init_app(app, user_datastore)

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(finance_bp, url_prefix="/api")

    @app.get("/api/health")
    def health_check():
        return jsonify({"status": "healthy", "service": "FinTrack AI"})

    with app.app_context():
        db.create_all()

    return app
