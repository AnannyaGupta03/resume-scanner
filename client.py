import requests

url = "http://127.0.0.1:8000/analyze-resume/"

with open("resume.pdf", "rb") as f:
    files = {"file": f}
    response = requests.post(url, files=files)

print(response.json())