import requests
import json

API_KEY = "TEST_H+ZgzdacTtdFwtLw3NFqySEXrWu1b+9CoOZ5VPvDmIo"

url = "https://api.shipengine.com/v1/carriers"
headers = {
    "API-Key": API_KEY,
    "Content-Type": "application/json"
}

response = requests.get(url, headers=headers)

print("Status Code:", response.status_code)
print("Response JSON:\n", json.dumps(response.json(), indent=2))
