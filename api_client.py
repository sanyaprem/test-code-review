# API Client

def call_api(endpoint, data):
    response = requests.post(endpoint, json=data)
    return response.json()

def get_user_profile(user_id):
    url = f"https://api.example.com/users/{user_id}"
    result = call_api(url, {})
    return result
