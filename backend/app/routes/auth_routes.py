from flask import Blueprint, request, jsonify
from app.models.user import User
from app import db
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from uuid import uuid4
import bcrypt

auth_bp = Blueprint("auth_bp", __name__)

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    required_fields = ["name", "email", "password"]
    missing = [field for field in required_fields if not data.get(field)]

    if missing:
        return jsonify({"message": f"Missing fields: {', '.join(missing)}"}), 400

    if len(data["password"]) < 6:
        return jsonify({"message": "Password must be at least 6 characters long"}), 400

    email = data["email"].strip().lower()

    if User.query.filter_by(email=email).first():
        return jsonify({"message": "An account with this email already exists"}), 409

    hashed_pw = bcrypt.hashpw(
        data["password"].encode("utf-8"),
        bcrypt.gensalt()
    )

    user = User(
        name=data["name"].strip(),
        email=email,
        password=hashed_pw.decode("utf-8"),
        fs_uniquifier=str(uuid4()),
    )

    db.session.add(user)
    db.session.commit()

    token = create_access_token(identity=str(user.id))
    return jsonify({"message": "User registered", "token": token, "user": user.to_dict()}), 201

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}

    if not data.get("email") or not data.get("password"):
        return jsonify({"message": "Email and password are required"}), 400

    user = User.query.filter_by(email=data["email"].strip().lower()).first()

    if user and bcrypt.checkpw(
        data["password"].encode("utf-8"),
        user.password.encode("utf-8")
    ):
        token = create_access_token(identity=str(user.id))
        return jsonify({"token": token, "user": user.to_dict()})

    return jsonify({"message": "Invalid credentials"}), 401

@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    user = User.query.get(get_jwt_identity())

    if not user:
        return jsonify({"message": "User not found"}), 404

    return jsonify({"user": user.to_dict()})
