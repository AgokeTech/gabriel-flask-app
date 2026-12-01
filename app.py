from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <h1>Welcome to My Auto Flask Application!</h1>
    <p>Hello Gabriel! Testing Git branch Versioning!</p>
    <p>I am learning Flask and Docker.</p>
    <p>My application is running successfully!</p>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
