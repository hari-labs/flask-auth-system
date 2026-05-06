from flask import Flask, request, jsonify, render_template
from pymongo import MongoClient
import os
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()

app = Flask(__name__)

client = MongoClient(os.getenv("MONGO_URI"))
db = client["testdb"]
users_collection = db["users"]


@app.route('/')
def login_page():
    return render_template('login.html')


@app.route('/signup-page')
def signup_page():
    return render_template('signup.html')

@app.route('/signup', methods=['POST'])
def signup():

    data = request.json

    if not data:
        return jsonify({"error": "Signup failed"}), 400

    email = data.get('email')
    password = data.get('password')
    name = data.get('name')
    role = data.get('role')

    if not email or not password or not name:
        return jsonify({"error": "Enter all required fields"}), 400

    existing_user = users_collection.find_one({"email": email})

    if existing_user:
        return jsonify({"error": "Email already exists"}), 409

    hashed_password = generate_password_hash(password)

    user = {
        "email": email,
        "password": hashed_password,
        "name": name,
        "role": role
    }

    users_collection.insert_one(user)

    return jsonify({"message": "Signup successful"}), 201


@app.route('/login', methods=['POST'])
def login():

    data = request.json

    if not data:
        return jsonify({"error": "Login failed"}), 400

    email = data.get('email')
    entered_password = data.get('password')

    if not email or not entered_password:
        return jsonify({"error": "Email and password required"}), 400

    user = users_collection.find_one(
        {'email': email},
        {'_id': 0}
    )

    if not user:
        return jsonify({"error": "Email doesn't exist"}), 404

    stored_hash = user['password']

    if check_password_hash(stored_hash, entered_password):
        return jsonify({
            "message": "Successfully logged in"
        }), 200

    else:
        return jsonify({
            "error": "Incorrect email or password"
        }), 400
    

@app.route('/users', methods=['GET'])
def get_users():
    users = list(users_collection.find({}, {"_id": 0}))
    return jsonify(users)



@app.route('/users', methods=['PUT'])
def update_user():
    data = request.json

    email = data.get('email')
    if not email:
        return jsonify({"error": "Email is required"}), 400
    
    updated_user ={}

    if data.get("name"):
        updated_user['name'] = data.get("name")
    
    if data.get("role"):
        updated_user['role'] = data.get("role")

    if not updated_user:
        return jsonify({"error": "No fields to update"}), 400
    
    result = users_collection.update_one({'email': email}, {"$set": updated_user})

    if result.matched_count == 0:
        return jsonify({"error": "User not found"}), 404

    if result.modified_count == 0:
        return jsonify({"message": "No changes made"})

    return jsonify({"message": "User updated successfully"})


@app.route('/users', methods=['DELETE'])
def delete_user():
    data = request.json
    email = data.get("email")

    if not email:
        return jsonify({"error": "Email required"}), 400

    result = users_collection.delete_one({"email": email})

    if result.deleted_count == 0:
        return jsonify({"error": "User not found"}), 404

    return jsonify({"message": "User deleted"})



if __name__ == "__main__":
    app.run(debug=True)
