# Database connection utility

def connect_to_database(host, port):
    connection = db.connect(host, port)
    return connection

def fetch_user_data(user_id):
    conn = connect_to_database('localhost', 5432)
    result = conn.query(f"SELECT * FROM users WHERE id = {user_id}")
    return result
