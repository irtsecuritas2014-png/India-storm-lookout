import datetime
import pytz
import requests

INDIAN_CITIES = {
    "Gurugram": (28.4595, 77.0266),
    "New Delhi": (28.6139, 77.2090),
    "Noida": (28.5355, 77.3910),
    "Mumbai": (19.0760, 72.8777),
    "Bengaluru": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707),
    "Kolkata": (22.5726, 88.3639),
    "Hyderabad": (17.3850, 78.4867),
    "Pune": (18.5204, 73.8567),
    "Ahmedabad": (23.0225, 72.5714),
    "Jaipur": (26.9124, 75.7873),
    "Chandigarh": (30.7333, 76.7794),
    "Lucknow": (26.8467, 80.9462),
    "Patna": (25.5941, 85.1376),
    "Bhopal": (23.2599, 77.4126),
    "Indore": (22.7196, 75.8577),
    "Guwahati": (26.1445, 91.7362),
    "Bhubaneswar": (20.2961, 85.8245),
    "Kochi": (9.9312, 76.2673),
    "Visakhapatnam": (17.6868, 83.2185),
    "Srinagar": (34.0837, 74.7973),
    "Dehradun": (30.3165, 78.0322),
    "Ranchi": (23.3441, 85.3096),
    "Raipur": (21.2514, 81.6296),
}


def check_all_india_storms():
  city_names = list(INDIAN_CITIES.keys())
  lats = ",".join(str(coords[0]) for coords in INDIAN_CITIES.values())
  lons = ",".join(str(coords[1]) for coords in INDIAN_CITIES.values())

  url = (
      f"https://open-meteo.com{lats}&longitude={lons}"
      "&hourly=weather_code,precipitation_probability,wind_gusts_10m,cape"
      "&timezone=Asia%2FKolkata&forecast_days=2"
  )

  response = requests.get(url)
  results = response.json()

  ist = pytz.timezone("Asia/Kolkata")
  now_ist = datetime.datetime.now(ist)
  current_hour_str = now_ist.strftime("%Y-%m-%dT%H:00")

  print(f"ALL-INDIA STORM LOOKOUT ({current_hour_str} IST)\n" + "=" * 50)
  active_storm_cities = 0

  for idx, city_data in enumerate(results):
    city = city_names[idx]
    hourly = city_data["hourly"]
    times = hourly["time"]
    codes = hourly["weather_code"]
    rain_prob = hourly["precipitation_probability"]
    gusts = hourly["wind_gusts_10m"]
    cape = hourly["cape"]

    try:
      start_idx = times.index(current_hour_str)
    except ValueError:
      start_idx = 0

    city_alerts = []
    for i in range(start_idx, min(start_idx + 6, len(times))):
      time_str = times[i].split("T")[1]
      w_code = codes[i]
      gust = gusts[i]
      storm_energy = cape[i]
      rain = rain_prob[i]

      is_thunderstorm = w_code in (95, 96, 99)
      high_storm_energy = storm_energy > 1000
      high_wind = gust > 40

      if is_thunderstorm or high_storm_energy or high_wind:
        city_alerts.append(
            f"   * {time_str} IST: Rain {rain}% | Gusts {gust} km/h | CAPE"
            f" {storm_energy} J/kg"
        )

    if city_alerts:
      active_storm_cities += 1
      print(f"\nALERT - {city.upper()}:")
      for alert in city_alerts:
        print(alert)

  if active_storm_cities == 0:
    print(
        "\nCLEAR - No severe storm indicators detected across any monitored"
        " cities in the next 6 hours."
    )


if __name__ == "__main__":
  check_all_india_storms()
