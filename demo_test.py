import json
from app import app

if __name__ == "__main__":
    with app.test_client() as client:
        # Root endpoint
        resp = client.get('/')
        print('GET / ->', resp.get_json())

        # Health endpoint
        resp = client.get('/health')
        print('GET /health ->', resp.get_json())

        # Chat endpoint (sample message)
        resp = client.post('/chat', json={"message": "Hello, chatbot!"})
        print('POST /chat ->', resp.get_json())
