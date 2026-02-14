import os
from PyPDF2 import PdfReader
from werkzeug.utils import secure_filename

import os
from werkzeug.utils import secure_filename
from flask import send_from_directory
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
CORS(app)

# Database config
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///ats.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


db = SQLAlchemy(app)

# User table
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)

# Create tables
with app.app_context():
    db.create_all()

# Health check
@app.route("/api/health")
def health():
    return jsonify({"status": "Backend is running 🚀"})

# Register API
@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.json
    email = data.get("email")
    password = data.get("password")
    role = data.get("role")

    if not email or not password or not role:
        return jsonify({"error": "Missing fields"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "User already exists"}), 400

    user = User(email=email, password=password, role=role)
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "User registered successfully"}), 201

# Login API
@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")

    user = User.query.filter_by(email=email, password=password).first()
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    return jsonify({
        "message": "Login successful",
        "user": {
            "id": user.id,
            "email": user.email,
            "role": user.role
        }
    })



# Resume Upload API


    # Read PDF text
    text = ""
    if filename.lower().endswith(".pdf"):
        try:
            reader = PdfReader(filepath)
            for page in reader.pages:
                text += page.extract_text() or ""
        except Exception as e:
            return jsonify({"error": "Failed to read PDF"}), 500

    # Very simple ATS score logic (demo)
    keywords = ["python", "java", "react", "flask", "sql", "aws"]
    score = 0
    text_lower = text.lower()

    for word in keywords:
        if word in text_lower:
            score += 1

    ats_score = int((score / len(keywords)) * 100)

    return jsonify({
        "message": "Resume uploaded successfully",
        "filename": filename,
        "ats_score": ats_score
    }), 200
@app.route("/api/resume/upload", methods=["POST"])
def upload_resume():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)

    # Simple fake ATS score for now
    ats_score = 50

    return jsonify({
        "message": "Resume uploaded successfully",
        "filename": filename,
        "ats_score": ats_score
    }), 200
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)