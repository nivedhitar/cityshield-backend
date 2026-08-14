def flood_risk(rainfall_mm, water_level_pct, forecast_rainfall_mm, historical_floods):
  score = (
      rainfall_mm * 0.4 +
      water_level_pct * 0.35 +
      forecast_rainfall_mm * 0.15 +
      historical_floods * 2.5
  )
  return min(round(score, 1), 100)

def earthquake_risk(magnitude, distance_km):
  if distance_km <= 0:
      distance_km = 1
  score = (magnitude * 15) - (distance_km * 0.5)
  return max(0, min(round(score, 1), 100))

def cyclone_risk(wind_speed_kmh, rainfall_mm, forecast_severity):
  score = (
      wind_speed_kmh * 0.3 +
      rainfall_mm * 0.3 +
      forecast_severity * 0.4
  )
  return min(round(score, 1), 100)

def overall_risk(flood, earthquake, cyclone):
  return round(max(flood, earthquake, cyclone), 1)

def risk_label(score):
  if score >= 81:
      return "CRITICAL"
  elif score >= 61:
      return "HIGH"
  elif score >= 31:
      return "MODERATE"
  else:
      return "LOW"