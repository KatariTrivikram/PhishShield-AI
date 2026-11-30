import urllib.request
import urllib.parse
import json

url1 = "https://www.google.com/search?q=whatsapp+web"
url2 = "https://www.google.com/search?q=whatsapp+web+testfresh123"

def send_req(test_url):
    data = json.dumps({"url": test_url}).encode('utf-8')
    req = urllib.request.Request("http://127.0.0.1:8000/api/v1/analyze", data=data, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as response:
            print(response.read().decode('utf-8'))
    except Exception as e:
        print(f"Error: {e}")

print("Sending request 1...")
send_req(url1)

print("Sending request 2...")
send_req(url2)
