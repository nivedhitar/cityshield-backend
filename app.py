from flask import Flask, jsonify
from flask_cors import CORS
import requests, os
from zones import ZONES
from risk_engine import flood_risk, earthquake_risk, cyclone_risk, overall_risk, risk_label
import random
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

@app.route("/api/risk")
def risk():
    results = []
    for zone in ZONES:
        # Simulate live-ish inputs for now — replace rainfall/water_level with real forecast data later
        rainfall = random.uniform(10, 90)
        water_level = random.uniform(10, 90)
        forecast_rainfall = random.uniform(10, 90)

        f_risk = flood_risk(rainfall, water_level, forecast_rainfall, zone["historical_floods"])
        e_risk = earthquake_risk(magnitude=0, distance_km=999)  # no live quake nearby by default
        c_risk = cyclone_risk(wind_speed_kmh=random.uniform(5, 60), rainfall_mm=rainfall, forecast_severity=random.uniform(10, 60))
        o_risk = overall_risk(f_risk, e_risk, c_risk)

        results.append({
            "zone": zone["name"],
            "flood_risk": f_risk,
            "earthquake_risk": e_risk,
            "cyclone_risk": c_risk,
            "overall_risk": o_risk,
            "label": risk_label(o_risk)
        })
    return jsonify(results)
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
