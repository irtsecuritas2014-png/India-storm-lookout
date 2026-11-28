import datetime
import time
import pytz
import requests

CITIES = {
    "Gurugram": (28.4595, 77.0266),
    "New Delhi": (28.6139, 77.2090),
    "Noida": (28.5355, 77.3910),
    "Chandigarh": (30.7333, 76.7794),
    "Jaipur": (26.9124, 75.7873),
    "Lucknow": (26.8467, 80.9462),
    "Dehradun": (30.3165, 78.0322),
    "Srinagar": (34.0837, 74.7973),
    "Mumbai": (19.0760, 72.8777),
    "Pune": (18.5204, 73.8567),
    "Ahmedabad": (23.0225, 72.5714),
    "Bhopal": (23.2599, 77.4126),
    "Indore": (22.7196, 75.8577),
    "Raipur": (21.2514, 81.6296),
    "Kolkata": (22.5726, 88.3639),
    "Patna": (25.5941, 85.1376),
    "Ranchi": (23.3441, 85.3096),
    "Bhubaneswar": (20.2961, 85.8245),
    "Guwahati": (26.1445, 91.7362),
    "Bengaluru": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707),
    "Hyderabad": (17.3850, 78.4867),
    "Visakhapatnam": (17.6868, 83.2185),
    "Kochi": (9.9312, 76.2673),
}

HEADERS = {
    "User-Agent": (
        "IndiaStormLookout/1.0"
        " (https://github.com/irtsecuritas2014-png/India-storm-lookout)"
    )
}


def fetch_city(lat, lon):
  url = f"https://met.no{lat:.4f}&lon={lon:.4f}"
  resp = requests.get(url, headers=HEADERS, timeout=15)
  resp.raise_for_status()
  return resp.json()["properties"]["timeseries"]


def build_dashboard():
  ist = pytz.timezone("Asia/Kolkata")
  now_utc = datetime.datetime.now(datetime.timezone.utc)
  now_ist = now_utc.astimezone(ist)
  display_time = now_ist.strftime("%d %b %Y, %I:%M %p IST")

  gurugram_html = ""
  alert_cards = []

  for city, (lat, lon) in CITIES.items():
    series = fetch_city(lat, lon)
    upcoming = [
        s
        for s in series
        if datetime.datetime.fromisoformat(s["time"].replace("Z", "+00:00"))
        >= now_utc - datetime.timedelta(hours=1)
    ][:6]

    rows = []
    has_storm = False
    for entry in upcoming:
      dt_ist = datetime.datetime.fromisoformat(
          entry["time"].replace("Z", "+00:00")
      ).astimezone(ist)
      t_str = dt_ist.strftime("%H:%M")
      details = entry.get("data", {}).get("instant", {}).get("details", {})
      next1 = entry.get("data", {}).get("next_1_hours", {})
      symbol = next1.get("summary", {}).get("symbol_code", "")
      rain_mm = next1.get("details", {}).get("precipitation_amount", 0.0)
      wind_kmh = round((details.get("wind_speed") or 0.0) * 3.6, 1)
      gust_raw = details.get("wind_speed_of_gust")
      gust_kmh = round(gust_raw * 3.6, 1) if gust_raw is not None else wind_kmh

      is_storm = ("thunder" in symbol) or (gust_kmh >= 40) or (rain_mm >= 10.0)
      if is_storm:
        has_storm = True

      if is_storm or city == "Gurugram":
        badge = "STORM RISK" if is_storm else "Clear"
        cls = "storm-row" if is_storm else ""
        cond = symbol.replace("_", " ").title() if symbol else "Clear"
        rows.append(
            f"<tr class='{cls}'><td>{t_str}</td><td>{badge}</td>"
            f"<td>{cond}</td><td>{rain_mm} mm</td><td>{gust_kmh} km/h</td></tr>"
        )

    if city == "Gurugram":
      tag = (
          "<span class='badge-alert'>STORM WATCH</span>"
          if has_storm
          else "<span class='badge-clear'>CLEAR</span>"
      )
      gurugram_html = (
          f"<div class='card g-card'><h2>Gurugram 6-Hour Outlook {tag}</h2>"
          "<table><tr><th>Time</th><th>Status</th><th>Sky</th><th>Rain</th><th>Wind/Gusts</th></tr>"
          + "".join(rows)
          + "</table></div>"
      )

    if has_storm:
      alert_cards.append(
          f"<div class='card a-card'><h3>{city}</h3>"
          "<table><tr><th>Time</th><th>Status</th><th>Sky</th><th>Rain</th><th>Wind/Gusts</th></tr>"
          + "".join(rows)
          + "</table></div>"
      )
    time.sleep(0.15)

  india_section = (
      "".join(alert_cards)
      if alert_cards
      else "<div class='card c-box'>All 24 major Indian cities are clear of"
      " severe storm indicators for the next 6 hours.</div>"
  )

  html = (
      "<!DOCTYPE html><html><head><meta charset='UTF-8'>"
      "<meta name='viewport' content='width=device-width,initial-scale=1'>"
      "<title>India Storm Lookout</title><style>"
      "body{font-family:system-ui,sans-serif;background:#0f172a;color:#f8fafc;margin:0;padding:20px;}"
      ".box{max-width:750px;margin:auto;}h1{color:#38bdf8;margin-bottom:4px;}"
      ".sub{color:#94a3b8;font-size:0.9rem;margin-bottom:20px;}"
      ".card{background:#1e293b;border-radius:10px;padding:16px;margin-bottom:16px;border:1px solid #334155;}"
      ".g-card{border-left:5px solid #38bdf8;}.a-card{border-left:5px solid #ef4444;}.c-box{border-left:5px solid #22c55e;color:#bbf7d0;}"
      "h2,h3{margin-top:0;display:flex;justify-content:space-between;align-items:center;}"
      ".badge-alert{background:#dc2626;color:#fff;font-size:0.75rem;padding:4px 8px;border-radius:6px;}"
      ".badge-clear{background:#16a34a;color:#fff;font-size:0.75rem;padding:4px 8px;border-radius:6px;}"
      "table{width:100%;border-collapse:collapse;font-size:0.9rem;}th,td{text-align:left;padding:8px;border-bottom:1px solid #334155;}th{color:#94a3b8;}"
      ".storm-row{background:rgba(239,68,68,0.15);font-weight:bold;}"
      "</style></head><body><div class='box'><h1>India Storm Lookout</h1>"
      f"<div class='sub'>Updates every 30 mins | Last checked: <strong>{display_time}</strong></div>"
      + gurugram_html
      + f"<h2>Active Storm Alerts ({len(alert_cards)})</h2>"
      + india_section
      + "</div></body></html>"
  )

  with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)


if __name__ == "__main__":
  build_dashboard()
