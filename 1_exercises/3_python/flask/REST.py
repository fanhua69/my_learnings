import requests
import json

response = requests.get("http://www.google.com")
#print(response.text)

response = requests.get("https://api.github.com")
data = response.json()
print(json.dumps(data, indent = 4))

print("Content_Type:",response.headers.get("Content-Type"))

print("status code:", response.status_code)
#print("headers:", response.headers)

params = {
    'q': 'python', 
    'sort': 'stars',
    'per_page': 1,
    'page': 1
    }

response = requests.get("https://api.github.com/search/repositories", params = params)
data = response.json()
print(f"total count: {data['total_count']}")
repo = data['items'][0]

print("repo name:", repo['full_name'])
print(f"stars: {repo['stargazers_count']}")
print(f"Description: {repo['description']}")


payload = {'username': 'john', 'password':'secret'}
response = requests.post("https://httpbin.org/post", data=payload)
print("Type of response:", type(response))
j = response.json();
print("type of j:", type(j))
jd = json.dumps(j, indent = 2)
print("type of jd:", type(jd))

with open ("json.txt", "w") as f:
    json.dump(j, f)

try:
    response=requests.get("https://api.github.com", timeout = .001)
    response.raise_for_status() 
except requests.exceptions.RequestException as e:
    print("Error:", e)



