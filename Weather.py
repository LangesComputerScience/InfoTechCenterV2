"""
INFOTECHCENTER V2 - WEATHER SYSTEM
Location: United Center, Chicago, Illinois

This screen is designed to open inside Welcome.py's existing Tkinter window.
It uses:
  - Open-Meteo for current conditions and forecasts (no API key required)
  - RainViewer for recent precipitation radar tiles
  - National Weather Service for active U.S. weather alerts

Install the map package if you want the interactive street map:
    pip install tkintermapview

The radar service is for personal/educational use and requires visible
attribution to RainViewer. Radar availability is best-effort.
"""

import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from urllib.request import Request, urlopen
from urllib.parse import urlencode
import json
import threading
import base64

# Optional embedded map support. The rest of the weather screen still works
# if tkintermapview is not installed.
try:
    import tkintermapview
    MAP_AVAILABLE = True
except ImportError:
    MAP_AVAILABLE = False


# ============================================================
# LOCATION AND DESIGN
# ============================================================

LOCATION_NAME = "UNITED CENTER • CHICAGO, IL"
LATITUDE = 41.8807
LONGITUDE = -87.6742

BACKGROUND = "#101923"
PANEL = "#192735"
PANEL_LIGHT = "#223545"
BLUE = "#7DD3FC"
WHITE = "#FFFFFF"
GRAY = "#A7B5C2"
GREEN = "#4ADE80"
YELLOW = "#FBBF24"
RED = "#FB7185"

FONT = "Arial"


def weather_description(code):
    """Translate Open-Meteo weather codes into readable conditions."""
    descriptions = {
        0: ("Clear", "☀"),
        1: ("Mostly clear", "🌤"),
        2: ("Partly cloudy", "⛅"),
        3: ("Overcast", "☁"),
        45: ("Fog", "🌫"),
        48: ("Freezing fog", "🌫"),
        51: ("Light drizzle", "🌦"),
        53: ("Drizzle", "🌦"),
        55: ("Heavy drizzle", "🌧"),
        56: ("Freezing drizzle", "🌧"),
        57: ("Heavy freezing drizzle", "🌧"),
        61: ("Light rain", "🌦"),
        63: ("Rain", "🌧"),
        65: ("Heavy rain", "🌧"),
        66: ("Freezing rain", "🌧"),
        67: ("Heavy freezing rain", "🌧"),
        71: ("Light snow", "🌨"),
        73: ("Snow", "🌨"),
        75: ("Heavy snow", "❄"),
        77: ("Snow grains", "❄"),
        80: ("Rain showers", "🌦"),
        81: ("Showers", "🌧"),
        82: ("Heavy showers", "⛈"),
        85: ("Snow showers", "🌨"),
        86: ("Heavy snow showers", "❄"),
        95: ("Thunderstorm", "⛈"),
        96: ("Thunderstorm / hail", "⛈"),
        99: ("Severe thunderstorm / hail", "⛈"),
    }
    return descriptions.get(code, ("Conditions unavailable", "🌡"))


def fetch_json(url, user_agent="InfoTechCenterV2 Weather Dashboard"):
    """Download JSON from a weather service."""
    request = Request(
        url,
        headers={
            "User-Agent": user_agent,
            "Accept": "application/geo+json, application/json"
        }
    )
    with urlopen(request, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_weather_data():
    """Get current weather, hourly forecast, and five-day forecast."""
    parameters = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "current": (
            "temperature_2m,relative_humidity_2m,apparent_temperature,"
            "is_day,precipitation,rain,showers,snowfall,weather_code,"
            "cloud_cover,pressure_msl,wind_speed_10m,wind_direction_10m,"
            "wind_gusts_10m"
        ),
        "hourly": (
            "temperature_2m,precipitation_probability,precipitation,"
            "weather_code,wind_speed_10m"
        ),
        "daily": (
            "weather_code,temperature_2m_max,temperature_2m_min,"
            "precipitation_probability_max,sunrise,sunset"
        ),
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "precipitation_unit": "inch",
        "timezone": "America/Chicago",
        "forecast_days": 5,
        "forecast_hours": 24,
    }

    url = "https://api.open-meteo.com/v1/forecast?" + urlencode(parameters)
    return fetch_json(url)


def fetch_weather_alerts():
    """Check the National Weather Service for active alerts near Chicago."""
    url = (
        "https://api.weather.gov/alerts/active?"
        f"point={LATITUDE},{LONGITUDE}"
    )
    try:
        data = fetch_json(url, "InfoTechCenterV2 (weather dashboard)")
        alerts = []
        for feature in data.get("features", []):
            properties = feature.get("properties", {})
            alerts.append({
                "event": properties.get("event", "Weather alert"),
                "headline": properties.get("headline") or "",
                "severity": properties.get("severity", "Unknown"),
                "expires": properties.get("expires") or ""
            })
        return alerts
    except Exception:
        # An alert-service issue should not prevent the weather screen loading.
        return None


def fetch_radar_image():
    """
    Get the latest RainViewer radar tile centered on the Chicago demo location.
    RainViewer's public API supplies recent radar frames; it does not provide
    future radar/nowcast data in its current free personal-use service.
    """
    metadata = fetch_json(
        "https://api.rainviewer.com/public/weather-maps.json"
    )
    frames = metadata.get("radar", {}).get("past", [])
    if not frames:
        raise RuntimeError("No recent radar frames are currently available.")

    latest_frame = frames[-1]
    host = metadata["host"].rstrip("/")
    path = latest_frame["path"].rstrip("/")

    tile_url = (
        f"{host}{path}/512/4/"
        f"{LATITUDE}/{LONGITUDE}/2/1_1.png"
    )

    request = Request(tile_url, headers={"User-Agent": "InfoTechCenterV2"})
    with urlopen(request, timeout=20) as response:
        image_bytes = response.read()

    frame_time = datetime.fromtimestamp(
        latest_frame["time"]
    ).strftime("%I:%M %p")

    return base64.b64encode(image_bytes).decode("ascii"), frame_time


# ============================================================
# WEATHER SCREEN
# ============================================================

def show_weather(parent, home_callback):
    """
    Display the Weather screen inside the shared InfoTechCenter window.

    parent: main content frame from Welcome.py
    home_callback: function that returns to the Welcome screen
    """
    screen = tk.Frame(parent, bg=BACKGROUND)
    screen.pack(fill="both", expand=True)

    # Keep references to images and map widgets so Tkinter does not discard them.
    screen.radar_photo = None
    screen.map_widget = None
    screen.refreshing = False

    # -------------------- HEADER -----------------------------

    header = tk.Frame(screen, bg=BACKGROUND)
    header.pack(fill="x", padx=22, pady=(12, 7))

    title_area = tk.Frame(header, bg=BACKGROUND)
    title_area.pack(side="left", fill="x", expand=True)

    tk.Label(
        title_area,
        text="WEATHER CENTER",
        font=(FONT, 22, "bold"),
        fg=BLUE,
        bg=BACKGROUND
    ).pack(anchor="w")

    tk.Label(
        title_area,
        text=LOCATION_NAME,
        font=(FONT, 10, "bold"),
        fg=GRAY,
        bg=BACKGROUND
    ).pack(anchor="w", pady=(2, 0))

    header_buttons = tk.Frame(header, bg=BACKGROUND)
    header_buttons.pack(side="right")

    status_label = tk.Label(
        header_buttons,
        text="CONNECTING...",
        font=(FONT, 9, "bold"),
        fg=YELLOW,
        bg=BACKGROUND
    )
    status_label.pack(side="left", padx=10)

    refresh_button = tk.Button(
        header_buttons,
        text="↻ REFRESH",
        font=(FONT, 10, "bold"),
        fg=WHITE,
        bg="#344454",
        activebackground="#455A70",
        activeforeground=WHITE,
        relief="flat",
        padx=12,
        pady=7,
        cursor="hand2"
    )
    refresh_button.pack(side="left", padx=5)

    home_button = tk.Button(
        header_buttons,
        text="⌂ HOME",
        font=(FONT, 10, "bold"),
        fg=WHITE,
        bg="#344454",
        activebackground="#455A70",
        activeforeground=WHITE,
        relief="flat",
        padx=12,
        pady=7,
        cursor="hand2",
        command=home_callback
    )
    home_button.pack(side="left", padx=5)

    # -------------------- MAIN CONTENT -----------------------

    content = tk.Frame(screen, bg=BACKGROUND)
    content.pack(fill="both", expand=True, padx=22, pady=(4, 10))

    content.grid_columnconfigure(0, weight=5, uniform="weather")
    content.grid_columnconfigure(1, weight=4, uniform="weather")
    content.grid_rowconfigure(0, weight=1)

    left_column = tk.Frame(content, bg=BACKGROUND)
    left_column.grid(row=0, column=0, sticky="nsew", padx=(0, 9))
    left_column.grid_columnconfigure(0, weight=1)

    right_column = tk.Frame(content, bg=BACKGROUND)
    right_column.grid(row=0, column=1, sticky="nsew", padx=(9, 0))
    right_column.grid_columnconfigure(0, weight=1)
    right_column.grid_rowconfigure(1, weight=1)

    # Current conditions card
    current_card = tk.Frame(
        left_column, bg=PANEL, padx=18, pady=12
    )
    current_card.grid(row=0, column=0, sticky="ew", pady=(0, 9))
    current_card.grid_columnconfigure(1, weight=1)

    tk.Label(
        current_card,
        text="CURRENT CONDITIONS",
        font=(FONT, 10, "bold"),
        fg=GRAY,
        bg=PANEL
    ).grid(row=0, column=0, columnspan=2, sticky="w")

    condition_icon = tk.Label(
        current_card,
        text="🌤",
        font=(FONT, 42),
        fg=BLUE,
        bg=PANEL
    )
    condition_icon.grid(row=1, column=0, rowspan=2, padx=(0, 15), sticky="w")

    temperature_label = tk.Label(
        current_card,
        text="--°",
        font=(FONT, 42, "bold"),
        fg=WHITE,
        bg=PANEL
    )
    temperature_label.grid(row=1, column=1, sticky="w")

    condition_label = tk.Label(
        current_card,
        text="Loading weather...",
        font=(FONT, 13, "bold"),
        fg=BLUE,
        bg=PANEL
    )
    condition_label.grid(row=2, column=1, sticky="w")

    feels_label = tk.Label(
        current_card,
        text="Feels like --°F",
        font=(FONT, 10),
        fg=GRAY,
        bg=PANEL
    )
    feels_label.grid(row=3, column=0, columnspan=2, sticky="w", pady=(5, 0))

    # Weather metrics
    metrics_card = tk.Frame(left_column, bg=PANEL, padx=12, pady=9)
    metrics_card.grid(row=1, column=0, sticky="ew", pady=(0, 9))
    metrics = {}

    metric_items = [
        ("HUMIDITY", "humidity"),
        ("WIND", "wind"),
        ("GUSTS", "gusts"),
        ("PRESSURE", "pressure"),
        ("CLOUD COVER", "clouds"),
        ("PRECIPITATION", "precipitation"),
    ]

    for index, (caption, key) in enumerate(metric_items):
        row = index // 3
        column = index % 3
        cell = tk.Frame(metrics_card, bg=PANEL)
        cell.grid(row=row, column=column, sticky="ew", padx=7, pady=5)
        metrics_card.grid_columnconfigure(column, weight=1)

        tk.Label(
            cell, text=caption, font=(FONT, 8, "bold"),
            fg=GRAY, bg=PANEL
        ).pack(anchor="w")

        value_label = tk.Label(
            cell, text="--", font=(FONT, 13, "bold"),
            fg=WHITE, bg=PANEL
        )
        value_label.pack(anchor="w")
        metrics[key] = value_label

    # Hourly forecast
    hourly_card = tk.Frame(left_column, bg=PANEL, padx=12, pady=9)
    hourly_card.grid(row=2, column=0, sticky="ew", pady=(0, 9))

    tk.Label(
        hourly_card,
        text="NEXT HOURS",
        font=(FONT, 10, "bold"),
        fg=BLUE,
        bg=PANEL
    ).pack(anchor="w", pady=(0, 7))

    hourly_row = tk.Frame(hourly_card, bg=PANEL)
    hourly_row.pack(fill="x")
    hourly_cells = []

    for index in range(6):
        cell = tk.Frame(hourly_row, bg=PANEL)
        cell.pack(side="left", expand=True, fill="x")
        time_label = tk.Label(
            cell, text="--", font=(FONT, 8, "bold"),
            fg=GRAY, bg=PANEL
        )
        time_label.pack()
        icon_label = tk.Label(
            cell, text="·", font=(FONT, 17),
            fg=BLUE, bg=PANEL
        )
        icon_label.pack(pady=1)
        temp_label = tk.Label(
            cell, text="--°", font=(FONT, 10, "bold"),
            fg=WHITE, bg=PANEL
        )
        temp_label.pack()
        rain_label = tk.Label(
            cell, text="--%", font=(FONT, 8),
            fg=BLUE, bg=PANEL
        )
        rain_label.pack()
        hourly_cells.append((time_label, icon_label, temp_label, rain_label))

    # Five-day forecast
    daily_card = tk.Frame(left_column, bg=PANEL, padx=12, pady=8)
    daily_card.grid(row=3, column=0, sticky="ew")

    tk.Label(
        daily_card,
        text="5-DAY OUTLOOK",
        font=(FONT, 10, "bold"),
        fg=BLUE,
        bg=PANEL
    ).pack(anchor="w", pady=(0, 4))

    daily_rows = []
    for index in range(5):
        row = tk.Frame(daily_card, bg=PANEL)
        row.pack(fill="x", pady=2)

        day_label = tk.Label(
            row, text="---", width=11, anchor="w",
            font=(FONT, 9, "bold"), fg=WHITE, bg=PANEL
        )
        day_label.pack(side="left")

        icon_label = tk.Label(
            row, text="·", width=3,
            font=(FONT, 12), fg=BLUE, bg=PANEL
        )
        icon_label.pack(side="left")

        condition_day_label = tk.Label(
            row, text="Loading...", width=18, anchor="w",
            font=(FONT, 8), fg=GRAY, bg=PANEL
        )
        condition_day_label.pack(side="left", fill="x", expand=True)

        temp_day_label = tk.Label(
            row, text="--° / --°", width=12, anchor="e",
            font=(FONT, 9, "bold"), fg=WHITE, bg=PANEL
        )
        temp_day_label.pack(side="right")

        daily_rows.append(
            (day_label, icon_label, condition_day_label, temp_day_label)
        )

    # Radar card
    radar_card = tk.Frame(right_column, bg=PANEL, padx=12, pady=10)
    radar_card.grid(row=0, column=0, sticky="nsew", pady=(0, 9))
    radar_card.grid_columnconfigure(0, weight=1)
    radar_card.grid_rowconfigure(1, weight=1)

    radar_header = tk.Frame(radar_card, bg=PANEL)
    radar_header.grid(row=0, column=0, sticky="ew")

    tk.Label(
        radar_header,
        text="LIVE PRECIPITATION RADAR",
        font=(FONT, 11, "bold"),
        fg=BLUE,
        bg=PANEL
    ).pack(side="left")

    radar_time_label = tk.Label(
        radar_header,
        text="Loading...",
        font=(FONT, 8),
        fg=GRAY,
        bg=PANEL
    )
    radar_time_label.pack(side="right")

    radar_display = tk.Label(
        radar_card,
        text="Loading Chicago radar...",
        font=(FONT, 11),
        fg=GRAY,
        bg="#0D1720",
        compound="center"
    )
    radar_display.grid(row=1, column=0, sticky="nsew", pady=(8, 5))

    tk.Label(
        radar_card,
        text="Radar imagery: RainViewer • Recent radar observations",
        font=(FONT, 8),
        fg=GRAY,
        bg=PANEL
    ).grid(row=2, column=0, sticky="w")

    # Map card
    map_card = tk.Frame(right_column, bg=PANEL, padx=12, pady=9)
    map_card.grid(row=1, column=0, sticky="nsew")
    map_card.grid_columnconfigure(0, weight=1)
    map_card.grid_rowconfigure(1, weight=1)

    tk.Label(
        map_card,
        text="CHICAGO LOCATION MAP",
        font=(FONT, 10, "bold"),
        fg=BLUE,
        bg=PANEL
    ).grid(row=0, column=0, sticky="w", pady=(0, 6))

    if MAP_AVAILABLE:
        try:
            map_widget = tkintermapview.TkinterMapView(
                map_card, corner_radius=8
            )
            map_widget.grid(row=1, column=0, sticky="nsew")
            map_widget.set_position(LATITUDE, LONGITUDE)
            map_widget.set_zoom(11)
            map_widget.set_marker(
                LATITUDE,
                LONGITUDE,
                text="United Center • Chicago"
            )
            screen.map_widget = map_widget
        except Exception as error:
            tk.Label(
                map_card,
                text=f"Map could not load:\n{error}",
                font=(FONT, 10),
                fg=GRAY,
                bg=PANEL
            ).grid(row=1, column=0, sticky="nsew")
    else:
        tk.Label(
            map_card,
            text=(
                "Interactive map package is not installed.\n\n"
                "To enable the map, run:\n"
                "pip install tkintermapview"
            ),
            font=(FONT, 10),
            fg=GRAY,
            bg=PANEL,
            justify="center"
        ).grid(row=1, column=0, sticky="nsew")

    # -------------------- DATA UPDATE FUNCTIONS ----------------

    def apply_weather_data(data):
        """Put downloaded weather values into the dashboard."""
        current = data["current"]
        description, icon = weather_description(
            int(current.get("weather_code", -1))
        )

        condition_icon.config(text=icon)
        temperature_label.config(
            text=f"{round(current['temperature_2m'])}°F"
        )
        condition_label.config(text=description.upper())
        feels_label.config(
            text=f"Feels like {round(current['apparent_temperature'])}°F"
        )

        metrics["humidity"].config(
            text=f"{current.get('relative_humidity_2m', '--')}%"
        )
        metrics["wind"].config(
            text=f"{round(current.get('wind_speed_10m', 0))} mph"
        )
        metrics["gusts"].config(
            text=f"{round(current.get('wind_gusts_10m', 0))} mph"
        )
        metrics["pressure"].config(
            text=f"{round(current.get('pressure_msl', 0))} hPa"
        )
        metrics["clouds"].config(
            text=f"{current.get('cloud_cover', '--')}%"
        )
        precipitation = current.get("precipitation", 0)
        metrics["precipitation"].config(
            text=f"{precipitation:.2f} in"
        )

        hourly = data.get("hourly", {})
        times = hourly.get("time", [])
        for index, labels in enumerate(hourly_cells):
            data_index = index + 1
            if data_index >= len(times):
                continue

            time_value = datetime.fromisoformat(times[data_index])
            code = int(hourly["weather_code"][data_index])
            hour_description, hour_icon = weather_description(code)

            labels[0].config(text=time_value.strftime("%I %p").lstrip("0"))
            labels[1].config(text=hour_icon)
            labels[2].config(
                text=f"{round(hourly['temperature_2m'][data_index])}°"
            )
            labels[3].config(
                text=f"{hourly['precipitation_probability'][data_index]}% rain"
            )

        daily = data.get("daily", {})
        for index, labels in enumerate(daily_rows):
            if index >= len(daily.get("time", [])):
                continue

            day_date = datetime.fromisoformat(daily["time"][index])
            day_description, day_icon = weather_description(
                int(daily["weather_code"][index])
            )

            labels[0].config(
                text="Today" if index == 0 else day_date.strftime("%a")
            )
            labels[1].config(text=day_icon)
            labels[2].config(
                text=(
                    f"{day_description} • "
                    f"{daily['precipitation_probability_max'][index]}% rain"
                )
            )
            labels[3].config(
                text=(
                    f"{round(daily['temperature_2m_max'][index])}° / "
                    f"{round(daily['temperature_2m_min'][index])}°"
                )
            )

        observed_time = datetime.fromisoformat(current["time"])
        status_label.config(
            text=f"UPDATED {observed_time.strftime('%I:%M %p')}",
            fg=GREEN
        )

    def apply_alerts(alerts):
        """Show a concise active-alert summary."""
        if alerts is None:
            alert_text = "WEATHER ALERTS: Unable to check right now"
            alert_color = YELLOW
        elif not alerts:
            alert_text = "WEATHER ALERTS: No active NWS alerts at this location"
            alert_color = GREEN
        else:
            first = alerts[0]
            alert_text = (
                f"WEATHER ALERT: {first['event'].upper()} "
                f"({first['severity']})"
            )
            alert_color = RED if first["severity"] in (
                "Severe", "Extreme"
            ) else YELLOW

        alert_bar.config(text=alert_text, fg=alert_color)

    def apply_radar(result):
        """Display the most recent radar image returned by RainViewer."""
        image_data, frame_time = result
        try:
            screen.radar_photo = tk.PhotoImage(data=image_data)
            radar_display.config(
                image=screen.radar_photo,
                text=""
            )
            radar_time_label.config(text=f"Frame: {frame_time}")
        except Exception as error:
            radar_display.config(
                image="",
                text=f"Radar image could not be displayed:\n{error}"
            )

    # Alert strip at the bottom of the screen
    alert_bar = tk.Label(
        screen,
        text="WEATHER ALERTS: Checking...",
        font=(FONT, 9, "bold"),
        fg=YELLOW,
        bg=BACKGROUND,
        anchor="w"
    )
    alert_bar.pack(fill="x", padx=24, pady=(0, 9))

    def refresh_all():
        """Download weather, alerts, and radar without freezing the GUI."""
        if screen.refreshing:
            return

        screen.refreshing = True
        refresh_button.config(state="disabled")
        status_label.config(text="UPDATING...", fg=YELLOW)

        def worker():
            results = {}
            try:
                results["weather"] = fetch_weather_data()
            except Exception as error:
                results["weather_error"] = str(error)

            results["alerts"] = fetch_weather_alerts()

            try:
                results["radar"] = fetch_radar_image()
            except Exception as error:
                results["radar_error"] = str(error)

            def finish():
                if not screen.winfo_exists():
                    return

                screen.refreshing = False
                refresh_button.config(state="normal")

                if "weather" in results:
                    apply_weather_data(results["weather"])
                else:
                    status_label.config(text="WEATHER OFFLINE", fg=RED)
                    condition_label.config(
                        text="Could not retrieve current weather"
                    )
                    messagebox.showwarning(
                        "Weather Connection",
                        "The weather service could not be reached.\n\n"
                        f"Details: {results['weather_error']}"
                    )

                apply_alerts(results.get("alerts"))

                if "radar" in results:
                    apply_radar(results["radar"])
                else:
                    radar_display.config(
                        image="",
                        text=(
                            "Radar is temporarily unavailable.\n\n"
                            "Try Refresh in a moment."
                        )
                    )
                    radar_time_label.config(text="Unavailable")

            screen.after(0, finish)

        threading.Thread(target=worker, daemon=True).start()

    refresh_button.config(command=refresh_all)

    # Start the first update automatically.
    refresh_all()

    # Return the screen frame in case the main application wants to manage it.
    return screen
