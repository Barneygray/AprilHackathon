from flask import Flask, request, jsonify
from pymongo import MongoClient
from bson import ObjectId, errors
from flask_cors import CORS
from datetime import datetime, timedelta
from functools import wraps
import bcrypt
import jwt
 
app = Flask(__name__)
CORS(app)
 
app.config["SECRET_KEY"] = "change-this-secret"
 
client = MongoClient("mongodb://127.0.0.1:27017")
db = client.moviesDB
movies = db.movies
users = db.users
 
 
def safe_object_id(value):
    try:
        return ObjectId(value)
    except errors.InvalidId:
        return None
 
 
def generate_token(user):
    payload = {
        "user_id": str(user["_id"]),
        "username": user["username"],
        "is_admin": user["is_admin"],
        "exp": datetime.utcnow() + timedelta(hours=2)
    }
    return jwt.encode(payload, app.config["SECRET_KEY"], algorithm="HS256")
 
 
def token_required(admin_only=False):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            auth = request.headers.get("Authorization")
            if not auth or not auth.startswith("Bearer "):
                return jsonify({"error": "Missing or invalid token"}), 401
 
            token = auth.split(" ")[1]
            try:
                decoded = jwt.decode(
                    token,
                    app.config["SECRET_KEY"],
                    algorithms=["HS256"]
                )
                request.user = decoded
 
                if admin_only and not decoded["is_admin"]:
                    return jsonify({"error": "Admin access required"}), 403
            except jwt.ExpiredSignatureError:
                return jsonify({"error": "Token expired"}), 401
            except jwt.InvalidTokenError:
                return jsonify({"error": "Invalid token"}), 401
 
            return fn(*args, **kwargs)
        return wrapper
    return decorator
 
 
@app.route("/auth/register", methods=["POST"])
def register():
    data = request.form if request.form else request.get_json(silent=True)
 
    if not data or "username" not in data or "password" not in data or "admin" not in data:
        return jsonify({"error": "username, password and admin required"}), 400
 
    admin_value = str(data["admin"]).lower()
    if admin_value not in ["true", "false"]:
        return jsonify({"error": "admin must be true or false"}), 400
 
    if users.find_one({"username": data["username"]}):
        return jsonify({"error": "User already exists"}), 409
 
    hashed_password = bcrypt.hashpw(
        str(data["password"]).encode("utf-8"),
        bcrypt.gensalt()
    )
 
    users.insert_one({
        "username": data["username"],
        "password": hashed_password,
        "is_admin": admin_value == "true",
        "created_at": datetime.utcnow()
    })
 
    return jsonify({
        "message": "User registered",
        "is_admin": admin_value == "true"
    }), 201
 
 
@app.route("/auth/login", methods=["POST"])
def login():
    data = request.form if request.form else request.get_json(silent=True)
 
    if not data or "username" not in data or "password" not in data:
        return jsonify({"error": "Invalid credentials"}), 401
 
    user = users.find_one({"username": data["username"]})
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401
 
    if not bcrypt.checkpw(
        str(data["password"]).encode("utf-8"),
        user["password"]
    ):
        return jsonify({"error": "Invalid credentials"}), 401
 
    token = generate_token(user)
 
    return jsonify({
        "token": token,
        "is_admin": user["is_admin"]
    }), 200
 
 
@app.route("/api/v1.0/users", methods=["GET"])
@token_required(admin_only=True)
def get_all_users():
    result = []
    for user in users.find({}, {"password": 0}):
        user["_id"] = str(user["_id"])
        result.append(user)
 
    return jsonify({
        "users": result,
        "count": len(result)
    })
 
 
@app.route("/api/v1.0/movies", methods=["GET"])
def get_movies():
    data = []
 
    for movie in movies.find():
        movie["_id"] = str(movie["_id"])
        data.append(movie)
 
    return jsonify({
        "count": len(data),
        "data": data
    }), 200
 
 
@app.route("/api/v1.0/movies/<string:id>", methods=["GET"])
@token_required(admin_only=False)
def get_movie(id):
    oid = safe_object_id(id)
    if not oid:
        return jsonify({"error": "Invalid movie ID"}), 400
 
    movie = movies.find_one({"_id": oid})
    if not movie:
        return jsonify({"error": "Movie not found"}), 404
 
    movie["_id"] = str(movie["_id"])
    return jsonify(movie)
 
 
@app.route("/api/v1.0/movies", methods=["POST"])
@token_required(admin_only=True)
def create_movie():
    required_fields = [
        "title", "genres", "year",
        "director", "plot",
        "posterUrl", "runtime", "actors"
    ]
 
    if not all(field in request.form for field in required_fields):
        return jsonify({"error": "Missing form data"}), 400
 
    movie = {
        "title": request.form["title"],
        "genres": request.form["genres"],
        "year": request.form["year"],
        "director": request.form["director"],
        "plot ": request.form["plot"],
        "posterUrl": request.form["posterUrl"],
        "runtime": request.form["runtime"],
        "actors": request.form["actors"],
        "created_at": datetime.utcnow()
    }
 
    result = movies.insert_one(movie)
    return jsonify({"id": str(result.inserted_id)}), 201
 
 
@app.route("/api/v1.0/movies/<string:id>", methods=["PUT"])
@token_required(admin_only=True)
def update_movie(id):
    oid = safe_object_id(id)
    if not oid:
        return jsonify({"error": "Invalid movie ID"}), 400
 
    updates = {}
    for field in [
        "title", "genres", "year",
        "director", "posterUrl",
        "runtime", "actors"
    ]:
        if field in request.form:
            updates[field] = request.form[field]
 
    if "plot" in request.form:
        updates["plot "] = request.form["plot"]
 
    if not updates:
        return jsonify({"error": "No data provided"}), 400
 
    updates["updated_at"] = datetime.utcnow()
 
    result = movies.update_one(
        {"_id": oid},
        {"$set": updates}
    )
 
    if result.matched_count != 1:
        return jsonify({"error": "Movie not found"}), 404
 
    return jsonify({"message": "Movie updated"}), 200
 
 
@app.route("/api/v1.0/movies/<string:id>", methods=["DELETE"])
@token_required(admin_only=True)
def delete_movie(id):
    oid = safe_object_id(id)
    if not oid:
        return jsonify({"error": "Invalid movie ID"}), 400
 
    result = movies.delete_one({"_id": oid})
    if result.deleted_count != 1:
        return jsonify({"error": "Movie not found"}), 404
 
    return jsonify({"message": "Movie deleted"}), 204
 
 
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5001,
        debug=False,
        use_reloader=False
    )