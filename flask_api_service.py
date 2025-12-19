# flask_api_service.py
# RESTful API service for product management
# Intentionally includes security, performance, and quality issues

from flask import Flask, request, jsonify
import sqlite3
import hashlib
import jwt
import os
import pickle
from datetime import datetime, timedelta

app = Flask(__name__)

# Hardcoded secrets (CRITICAL SECURITY ISSUE!)
SECRET_KEY = "my-secret-key-12345"
JWT_SECRET = "jwt-secret-key-67890"
ADMIN_PASSWORD = "admin123"

# Database file path (no encryption!)
DB_FILE = "/tmp/products.db"

# Global state (bad practice)
active_tokens = []
request_cache = {}

# Initialize database (SQL injection in schema!)
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # No error handling
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT,
            price REAL,
            description TEXT,
            stock INTEGER
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT,
            password TEXT,
            role TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

# SQL Injection vulnerability
@app.route('/api/products/search', methods=['GET'])
def search_products():
    search_term = request.args.get('q', '')
    
    # Building SQL query with string concatenation (SQL INJECTION!)
    query = f"SELECT * FROM products WHERE name LIKE '%{search_term}%' OR description LIKE '%{search_term}%'"
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # No error handling
    cursor.execute(query)
    results = cursor.fetchall()
    
    conn.close()
    
    # Returning raw database results (information disclosure)
    return jsonify(results)

# No authentication required (security issue!)
@app.route('/api/products', methods=['POST'])
def create_product():
    # No input validation
    data = request.get_json()
    
    name = data.get('name')
    price = data.get('price')  # No type checking
    description = data.get('description')
    stock = data.get('stock')
    
    # SQL Injection vulnerability
    query = f"INSERT INTO products (name, price, description, stock) VALUES ('{name}', {price}, '{description}', {stock})"
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    try:
        cursor.execute(query)
        conn.commit()
        product_id = cursor.lastrowid
    except Exception as e:
        # Exposing internal error messages
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()
    
    return jsonify({'id': product_id, 'message': 'Product created'}), 201

# Inefficient - fetches all products (O(n) performance)
@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    # Fetching ALL products then filtering (inefficient!)
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM products")
    all_products = cursor.fetchall()
    
    conn.close()
    
    # Linear search through all products (should use WHERE clause!)
    for product in all_products:
        if product[0] == product_id:
            return jsonify({
                'id': product[0],
                'name': product[1],
                'price': product[2],
                'description': product[3],
                'stock': product[4]
            })
    
    return jsonify({'error': 'Product not found'}), 404

# Weak authentication with MD5
@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    
    username = data.get('username')
    password = data.get('password')
    
    # MD5 hashing (weak and deprecated!)
    password_hash = hashlib.md5(password.encode()).hexdigest()
    
    # SQL Injection vulnerability
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password_hash}'"
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute(query)
    user = cursor.fetchone()
    
    conn.close()
    
    if user:
        # Creating JWT with hardcoded secret
        token = jwt.encode(
            {
                'user_id': user[0],
                'username': user[1],
                'role': user[3],
                'exp': datetime.utcnow() + timedelta(hours=24)
            },
            JWT_SECRET,
            algorithm='HS256'
        )
        
        # Storing token in global list (memory leak!)
        active_tokens.append(token)
        
        return jsonify({'token': token})
    
    return jsonify({'error': 'Invalid credentials'}), 401

# Pickle deserialization (CRITICAL VULNERABILITY!)
@app.route('/api/import', methods=['POST'])
def import_data():
    # No authentication check!
    
    file = request.files.get('file')
    
    if file:
        # Unsafe deserialization (arbitrary code execution!)
        data = pickle.load(file)
        
        # Processing untrusted data
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        for item in data:
            # SQL Injection in loop
            query = f"INSERT INTO products (name, price, description, stock) VALUES ('{item['name']}', {item['price']}, '{item['description']}, {item['stock']})"
            cursor.execute(query)
        
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'Data imported'})
    
    return jsonify({'error': 'No file provided'}), 400

# Eval usage (CRITICAL VULNERABILITY!)
@app.route('/api/calculate', methods=['POST'])
def calculate():
    data = request.get_json()
    
    expression = data.get('expression')
    
    # Using eval on user input (arbitrary code execution!)
    try:
        result = eval(expression)
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# No rate limiting (DoS vulnerability)
@app.route('/api/products/bulk', methods=['GET'])
def get_all_products():
    # No pagination (performance issue!)
    # Can return millions of records
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM products")
    all_products = cursor.fetchall()
    
    conn.close()
    
    # Converting to JSON (memory intensive for large datasets)
    products = []
    for product in all_products:
        products.append({
            'id': product[0],
            'name': product[1],
            'price': product[2],
            'description': product[3],
            'stock': product[4]
        })
    
    return jsonify(products)

# Inefficient search with nested loops (O(n²))
@app.route('/api/products/recommend/<int:product_id>', methods=['GET'])
def recommend_products(product_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Fetch all products
    cursor.execute("SELECT * FROM products")
    all_products = cursor.fetchall()
    
    # Get current product
    current_product = None
    for p in all_products:
        if p[0] == product_id:
            current_product = p
            break
    
    if not current_product:
        return jsonify({'error': 'Product not found'}), 404
    
    # Nested loops to find similar products (O(n²))
    recommendations = []
    for product in all_products:
        if product[0] == product_id:
            continue
        
        # Comparing every word in description (very inefficient!)
        current_words = current_product[3].lower().split()
        product_words = product[3].lower().split()
        
        similarity = 0
        for word1 in current_words:
            for word2 in product_words:
                if word1 == word2:
                    similarity += 1
        
        if similarity > 0:
            recommendations.append({
                'id': product[0],
                'name': product[1],
                'similarity': similarity
            })
    
    conn.close()
    
    # Bubble sort (O(n²) sorting algorithm!)
    n = len(recommendations)
    for i in range(n):
        for j in range(0, n-i-1):
            if recommendations[j]['similarity'] < recommendations[j+1]['similarity']:
                recommendations[j], recommendations[j+1] = recommendations[j+1], recommendations[j]
    
    return jsonify(recommendations[:5])

# Debug endpoint exposing sensitive info
@app.route('/api/debug/tokens', methods=['GET'])
def debug_tokens():
    # Exposing all active tokens (CRITICAL SECURITY ISSUE!)
    return jsonify({
        'active_tokens': active_tokens,
        'count': len(active_tokens)
    })

# No CORS protection
@app.route('/api/admin/delete-all', methods=['DELETE'])
def delete_all_products():
    # No authentication check!
    # No confirmation required!
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM products")
    conn.commit()
    
    deleted_count = cursor.rowcount
    conn.close()
    
    return jsonify({'message': f'Deleted {deleted_count} products'})

# File path traversal vulnerability
@app.route('/api/export/<path:filename>', methods=['GET'])
def export_data(filename):
    # No path validation (directory traversal!)
    try:
        with open(f'/tmp/exports/{filename}', 'r') as f:
            data = f.read()
        return data
    except Exception as e:
        return jsonify({'error': str(e)}), 404

# Main execution
if __name__ == '__main__':
    init_db()
    
    # Running in debug mode in production (security issue!)
    # Exposing on all interfaces (0.0.0.0)
    app.run(debug=True, host='0.0.0.0', port=5000)