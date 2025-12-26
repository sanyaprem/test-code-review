# File operations

def read_config():
    f = open('/etc/config.txt')
    data = f.read()
    return data

def save_data(filename, content):
    with open(filename, 'w') as f:
        f.write(content)

def process_user_input(user_id):
    config = read_config()
    query = f"SELECT * FROM config WHERE user={user_id}"
    return query