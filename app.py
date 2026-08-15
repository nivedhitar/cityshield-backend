from flask import Flask, jsonify
from flask_cors import CORS
import requests, os
from zones import ZONES
sos_reports = []  # simple in-memory store — resets when server restarts, fine for a hackathon demo
from risk_engine import flood_risk, earthquake_risk, cyclone_risk, overall_risk, risk_label
import random
app = Flask(__name__)
CORS(app)

from resources import RESCUE_TEAMS, SHELTERS, HOSPITALS
import math

def distance_km(lat1, lng1, lat2, lng2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2)**2
    return R * 2 * math.asin(math.sqrt(a))

def nearest(lat, lng, resource_list):
    best = min(resource_list, key=lambda r: distance_km(lat, lng, r["lat"], r["lng"]))
    dist = round(distance_km(lat, lng, best["lat"], best["lng"]), 1)
    return {**best, "distance_km": dist}

OWM_KEY = os.environ.get("OWM_API_KEY")

from zones import ZONES

@app.route("/api/nearest/<zone_id>")
def nearest_resources(zone_id):
    zone = next((z for z in ZONES if z["id"] == zone_id), None)
    if not zone:
        return jsonify({"error": "zone not found"}), 404
    return jsonify({
        "zone": zone["name"],
        "rescue_team": nearest(zone["lat"], zone["lng"], RESCUE_TEAMS),
        "shelter": nearest(zone["lat"], zone["lng"], SHELTERS),
        "hospital": nearest(zone["lat"], zone["lng"], HOSPITALS),
    })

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

@app.route("/api/simulate", methods=["POST"])
def simulate():
    from flask import request
    data = request.get_json()
    hazard = data.get("hazard")
    severity = float(data.get("severity", 80))
    zone_id = data.get("zone_id")

    zone = next((z for z in ZONES if z["id"] == zone_id), None)
    if not zone:
        return jsonify({"error": "zone not found"}), 404

    label = risk_label(severity)
    resources = {
        "rescue_team": nearest(zone["lat"], zone["lng"], RESCUE_TEAMS),
        "shelter": nearest(zone["lat"], zone["lng"], SHELTERS),
        "hospital": nearest(zone["lat"], zone["lng"], HOSPITALS),
    }
    return jsonify({
        "zone": zone["name"],
        "hazard": hazard,
        "overall_risk": severity,
        "label": label,
        "response": resources
    })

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
from datetime import datetime

@app.route("/api/sos", methods=["POST"])
def submit_sos():
    from flask import request
    data = request.get_json()
    report = {
        "id": len(sos_reports) + 1,
        "lat": data.get("lat"),
        "lng": data.get("lng"),
        "severity": data.get("severity"),
        "note": data.get("note", ""),
        "timestamp": datetime.utcnow().isoformat()
    }
    sos_reports.append(report)
    return jsonify(report), 201

@app.route("/api/sos", methods=["GET"])
def get_sos():
    return jsonify(sos_reports)
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
