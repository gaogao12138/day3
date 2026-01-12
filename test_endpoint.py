import requests

try:
    response = requests.get('http://127.0.0.1:5000/ai/model-management')
    print(f"Status code: {response.status_code}")
    print(f"Response content: {response.text[:500]}...")  # Print first 500 chars
except Exception as e:
    print(f"Error: {e}")