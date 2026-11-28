import datetime
import time
import pytz
import requests

INDIA_LOCATIONS = {
    "Gurugram": (28.4595, 77.0266),
    "New Delhi": (28.6139, 77.2090),
    "Noida": (28.5355, 77.3910),
    "Faridabad": (28.4089, 77.3178),
    "Ghaziabad": (28.6692, 77.4538),
    "Rohtak": (28.8955, 76.6066),
    "Hisar": (29.1492, 75.7217),
    "Ambala": (30.3782, 76.7767),
    "Panipat": (29.3909, 76.9635),
    "Karnal": (29.6857, 76.9905),
    "Chandigarh": (30.7333, 76.7794),
    "Ludhiana": (30.9010, 75.8573),
    "Amritsar": (31.6340, 74.8723),
    "Shimla": (31.1048, 77.1734),
    "Manali": (32.2432, 77.1892),
    "Dehradun": (30.3165, 78.0322),
    "Haridwar": (29.9457, 78.1642),
    "Nainital": (29.3919, 79.4542),
    "Jammu": (32.7266, 74.8570),
    "Srinagar": (34.0837, 74.7973),
    "Leh": (34.1526, 77.5771),
    "Lucknow": (26.8467, 80.9462),
    "Kanpur": (26.4499, 80.3319),
    "Varanasi": (25.3176, 82.9739),
    "Prayagraj": (25.4358, 81.8463),
    "Agra": (27.1767, 78.0081),
    "Meerut": (28.9845, 77.7064),
    "Jaipur": (26.9124, 75.7873),
    "Jodhpur": (26.2389, 73.0243),
    "Udaipur": (24.5854, 73.7125),
    "Kota": (25.2138, 75.8648),
    "Bikaner": (28.0229, 73.3119),
    "Jaisalmer": (26.9157, 70.9083),
    "Mumbai": (19.0760, 72.8777),
    "Pune": (18.5204, 73.8567),
    "Nagpur": (21.1458, 79.0882),
    "Nashik": (19.9975, 73.7898),
    "Ahmedabad": (23.0225, 72.5714),
    "Surat": (21.1702, 72.8311),
    "Vadodara": (22.3072, 73.1812),
    "Rajkot": (22.3039, 70.8022),
    "Bhuj": (23.2420, 69.6669),
    "Panaji": (15.4909, 73.8278),
    "Bhopal": (23.2599, 77.4126),
    "Indore": (22.7196, 75.8577),
    "Jabalpur": (23.1815, 79.9864),
    "Gwalior": (26.2183, 78.1828),
    "Raipur": (21.2514, 81.6296),
    "Kolkata": (22.5726, 88.3639),
    "Siliguri": (26.7271, 88.3953),
    "Darjeeling": (27.0410, 88.2663),
    "Patna": (25.5941, 85.1376),
    "Ranchi": (23.3441, 85.3096),
    "Bhubaneswar": (20.2961, 85.8245),
    "Puri": (19.8135, 85.8312),
    "Guwahati": (26.1445, 91.7362),
    "Shillong": (25.5788, 91.8933),
    "Imphal": (24.8170, 93.9368),
    "Agartala": (23.8315, 91.2868),
    "Gangtok": (27.3389, 88.6065),
    "Bengaluru": (12.9716, 77.5946),
    "Mysuru": (12.2958, 76.6394),
    "Mangaluru": (12.9141, 74.8560),
    "Chennai": (13.0827, 80.2707),
    "Coimbatore": (11.0168, 76.9558),
    "Madurai": (9.9252, 78.1198),
    "Hyderabad": (17.3850, 78.4867),
    "Visakhapatnam": (17.6868, 83.2185),
    "Vijayawada": (16.5062, 80.6480),
    "Kochi": (9.9312, 76.2673),
    "Thiruvananthapuram": (8.5241, 76.9366),
    "Port Blair": (11.6234, 92.7265),
}


def fetch_batch(batch_items):
  lats = ",".join(str(coords[0]) for _, coords in batch_items)
  lons = ",".join(str(coords[1]) for _, coords in batch_items)
  params = {
      "latitude": lats,
      "longitude": lons,
      "hourly": "weather_code,precipitation_probability,wind_gusts_10m,cape",
      "timezone": "Asia/Kolkata",
      "forecast_days": 2,
  }
  headers = {"User-Agent": "IndiaStormLookout/1.0"}

  for attempt in range(3):
    resp = requests.get(
        "https://open-meteo.com",
        params=params,
        headers=headers,
        timeout=20,
    )
    if resp.status_code == 200 and resp.text.strip():
      data = resp.json()
      return data if isinstance(data, list) else [data]
    time.sleep(2)
  raise RuntimeError(
      f"Open-Meteo failed ({resp.status_code}): {resp.text[:150]}"
  )


def build_dashboard():
  items = list(INDIA_LOCATIONS.items())
  results = []
  # Fetch in small batches of 20 so the API never drops the connection
  for i in range(0, len(items), 20):
    results.extend(fetch_batch(items[i : i + 20]))
    time.sleep(1)

  ist = pytz.timezone("Asia/Kolkata")
  now_ist = datetime.datetime.now(ist)
  current_hour_str = now_ist.strftime("%Y-%m-%dT%H:00")
  display_time = now_ist.strftime("%d %b %Y, %I:%M %p IST")

  gurugram_html = ""
  alert_cards = []

  for idx, data in enumerate(results):
    city = items[idx][0]
    hourly = data["hourly"]
    times = hourly["time"]
    codes = hourly["weather_code"]
    rain_prob = hourly["precipitation_probability"]
    gusts = hourly["wind_gusts_10m"]
    cape = hourly["cape"]

    try:
      start_idx = times.index(current_hour_str)
    except ValueError:
      start_idx = 0

    rows = []
    has_storm = False
    for i in range(start_idx, min(start_idx + 6, len(times))):
      t_str = times[i][-5:]
      is_storm = codes[i] in (95, 96, 99) or cape[i] > 1000 or gusts[i] > 40
      if is_storm:
        has_storm = True
      if is_storm or city == "Gurugram":
        badge = "STORM RISK" if is_storm else "Clear"
        row_cls = "storm-row" if is_storm else ""
        rows.append(
            f"<tr class='{row_cls}'><td>{t_str}</td><td>{badge}</td>"
            f"<td>{rain_prob[i]}%</td><td>{gusts[i]} km/h</td><td>{cape[i]} J/kg</td></tr>"
        )

    if city == "Gurugram":
      status_banner = (
          "<span class='badge-alert'>STORM WATCH ACTIVE</span>"
          if has_storm
          else "<span class='badge-clear'>NO SEVERE STORMS</span>"
      )
      gurugram_html = (
          "<div class='card gurugram-card'>"
          f"<h2>Gurugram 6-Hour Outlook {status_banner}</h2>"
          "<table><tr><th>Time</th><th>Status</th><th>Rain</th><th>Wind Gusts</th><th>CAPE</th></tr>"
          + "".join(rows)
          + "</table></div>"
      )

    if has_storm:
      alert_cards.append(
          "<div class='card alert-card'>"
          f"<h3>{city}</h3>"
          "<table><tr><th>Time</th><th>Status</th><th>Rain</th><th>Wind Gusts</th><th>CAPE</th></tr>"
          + "".join(rows)
          + "</table></div>"
      )

  if not alert_cards:
    india_section = (
        "<div class='card clear-box'>All 72 monitored cities and districts across"
        " India are clear of severe storm indicators for the next 6 hours.</div>"
    )
  else:
    india_section = "".join(alert_cards)

  html = (
      "<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'>"
      "<meta name='viewport' content='width=device-width, initial-scale=1.0'>"
      "<title>India Storm Lookout</title><style>"
      "body{font-family:system-ui,sans-serif;background:#0f172a;color:#f8fafc;margin:0;padding:20px;}"
      ".container{max-width:800px;margin:auto;}"
      "h1{margin-bottom:4px;color:#38bdf8;}"
      ".sub{color:#94a3b8;font-size:0.9rem;margin-bottom:20px;}"
      ".card{background:#1e293b;border-radius:10px;padding:16px;margin-bottom:16px;border:1px solid #334155;}"
      ".gurugram-card{border-left:5px solid #38bdf8;}"
      ".alert-card{border-left:5px solid #ef4444;}"
      ".clear-box{border-left:5px solid #22c55e;color:#bbf7d0;}"
      "h2,h3{margin-top:0;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;}"
      ".badge-alert{background:#dc2626;color:white;font-size:0.75rem;padding:4px 8px;border-radius:6px;}"
      ".badge-clear{background:#16a34a;color:white;font-size:0.75rem;padding:4px 8px;border-radius:6px;}"
      "table{width:100%;border-collapse:collapse;font-size:0.9rem;}"
      "th,td{text-align:left;padding:8px;border-bottom:1px solid #334155;}"
      "th{color:#94a3b8;}"
      ".storm-row{background:rgba(239,68,68,0.15);font-weight:bold;}"
      "</style></head><body><div class='container'>"
      "<h1>India Storm Lookout</h1>"
      f"<div class='sub'>Auto-updates every 30 mins | Last checked: <strong>{display_time}</strong></div>"
      + gurugram_html
      + f"<h2>Active All-India Storm Alerts ({len(alert_cards)})</h2>"
      + india_section
      + "</div></body></html>"
  )

  with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)
  print("Successfully generated index.html")


if __name__ == "__main__":
  build_dashboard()
