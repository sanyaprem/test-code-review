# user_auth.py - User authentication module with intentional issues

import os
import hashlib

# Store users in memory (bad practice)
users_database = {}

def register_user(username, password, email):
    # No input validation
    user_id = len(users_database) + 1
    
    # Weak password hashing (MD5)
    password_hash = hashlib.md5(password.encode()).hexdigest()
    
    users_database[username] = {
        'id': user_id,
        'password': password_hash,
        'email': email,
        'is_admin': False
    }
    
    print(f"User {username} registered successfully!")
    return user_id

def login_user(username, password):
    # Vulnerable to timing attacks
    if username not in users_database:
        return False
    
    # Direct password comparison (timing attack)
    user = users_database[username]
    password_hash = hashlib.md5(password.encode()).hexdigest()
    
    if user['password'] == password_hash:
        print(f"Welcome {username}!")
        return True
    else:
        print("Invalid credentials")
        return False

def get_user_data(username):
    # No access control checks
    return users_database.get(username)

def update_email(username, new_email):
    # SQL injection vulnerable (if this were using SQL)
    # No email validation
    if username in users_database:
        users_database[username]['email'] = new_email
        return True
    return False

def search_users(query):
    # Inefficient O(n) search
    results = []
    for username, data in users_database.items():
        if query.lower() in username.lower():
            results.append({
                'username': username,
                'email': data['email']
            })
    return results

# Hardcoded admin credentials (security issue)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

def make_admin(username, admin_password):
    # Hardcoded password check
    if admin_password == ADMIN_PASSWORD:
        if username in users_database:
            users_database[username]['is_admin'] = True
            print(f"{username} is now an admin!")
            return True
    return False

# Test code without main guard
register_user("alice", "password123", "alice@example.com")
register_user("bob", "qwerty", "bob@example.com")
login_user("alice", "password123")
print(get_user_data("alice"))
