from flask import Flask, jsonify
import socket, datetime

app = Flask(__name__)

@app.route("/api/health")
def health():
    return jsonify(status="ok", hostname=socket.gethostname())

@app.route("/api/data")
def data():
    return jsonify(
        message="Hello from the backend microservice!",
        hostname=socket.gethostname(),
        time=datetime.datetime.utcnow().isoformat()
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
