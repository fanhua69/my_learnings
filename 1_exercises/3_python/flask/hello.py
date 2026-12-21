from flask import Flask
app = Flask(__name__)

print("App Type:", type(app))

@app.route("/")
def hello():
    return "Hello World David 2"

if __name__ == "__main__":
    app.run(host="127.0.0.1", port = 5000)

