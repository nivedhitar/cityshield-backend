from flask import Flask, jsonify
from flask_cors import CORS
import requests, os

app = Flask(__name__)
CORS(app)

OWM_KEY = os.environ.get("OWM_API_KEY")


@app.route("/")
def home():
    return jsonify({"status": "CityShield backend running"})


@app.route("/api/weather/<city>")
def weather(city):
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={OWM_KEY}&units=metric"
    r = requests.get(url)
    return jsonify(r.json())


@app.route("/api/earthquakes")
def earthquakes():
    url = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson"
    r = requests.get(url)
    return jsonify(r.json())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
