
import tkinter as tk
from tkinter import messagebox
import tkintermapview
import math

# ============================================================
# INFOTECHCENTER - GASOLINE SYSTEM V1.4
# Embedded GPS Map Edition
# ============================================================

# -------------------- VEHICLE SETTINGS ----------------------

FUEL_PERCENT = 68
TANK_CAPACITY = 24.0

GALLONS_REMAINING = (FUEL_PERCENT / 100) * TANK_CAPACITY

# Simulated starting location: United Center, Chicago
START_LATITUDE = 41.8807
START_LONGITUDE = -87.6742

# -------------------- COLORS --------------------------------

BACKGROUND = "#101923"
PANEL = "#192735"
PANEL_LIGHT = "#223545"
BLUE = "#7DD3FC"
GREEN = "#4ADE80"
WHITE = "#FFFFFF"
GRAY = "#A7B5C2"
ORANGE = "#FBBF24"

# -------------------- GAS STATIONS --------------------------
# Demonstration station data.
# Prices are examples, NOT live fuel prices.
# Coordinates are approximate map locations.

stations = [
    {
        "name": "Shell - Western Avenue",
        "address": "45 N Western Ave, Chicago, IL",
        "latitude": 41.8820,
        "longitude": -87.6860,
        "price": 2.89
    },
    {
        "name": "Shell - Jackson Boulevard",
        "address": "1001 W Jackson Blvd, Chicago, IL",
        "latitude": 41.8775,
        "longitude": -87.6525,
        "price": 3.05
    },
    {
        "name": "Shell - Van Buren Street",
        "address": "1160 W Van Buren St, Chicago, IL",
        "latitude": 41.8760,
        "longitude": -87.6560,
        "price": 2.95
    }
]


# -------------------- DISTANCE CALCULATION ------------------

def calculate_distance(lat1, lon1, lat2, lon2):

    earth_radius = 3958.8

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)

    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    difference_lat = lat2 - lat1
    difference_lon = lon2 - lon1

    a = (
        math.sin(difference_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(difference_lon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius * c


# Calculate approximate distances from United Center

for station in stations:

    station["distance"] = calculate_distance(
        START_LATITUDE,
        START_LONGITUDE,
        station["latitude"],
        station["longitude"]
    )

stations.sort(key=lambda station: station["distance"])


def show_fuel(parent, home_callback):
    """
    Display the original Fuel V1.4 interface inside the Welcome window.

    parent: shared content frame supplied by Welcome.py
    home_callback: function that returns to the Welcome screen
    """
    fuel_screen = tk.Frame(parent, bg=BACKGROUND)
    fuel_screen.pack(fill="both", expand=True)

    # -------------------- HEADER --------------------------------

    header = tk.Frame(
        fuel_screen,
        bg=BACKGROUND,
        height=75
    )

    header.pack(fill="x", padx=20, pady=(15, 5))

    header.pack_propagate(False)

    title_label = tk.Label(
        header,
        text="INFOTECHCENTER",
        font=("Arial", 24, "bold"),
        fg=BLUE,
        bg=BACKGROUND
    )

    title_label.pack(side="left", anchor="center")

    version_label = tk.Label(
        header,
        text="GASOLINE SYSTEM V1.4",
        font=("Arial", 11, "bold"),
        fg=GRAY,
        bg=BACKGROUND
    )

    version_label.pack(side="right", anchor="center")

    # HOME button returns to the Welcome screen.
    home_button = tk.Button(
        header,
        text="⌂  HOME",
        font=("Arial", 10, "bold"),
        fg=BACKGROUND,
        bg=BLUE,
        activebackground=GREEN,
        relief="flat",
        cursor="hand2",
        command=home_callback
    )
    home_button.pack(side="right", padx=15, anchor="center")


    # -------------------- MAIN CONTENT -------------------------

    main_frame = tk.Frame(
        fuel_screen,
        bg=BACKGROUND
    )

    main_frame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    main_frame.grid_columnconfigure(0, weight=0, minsize=350)
    main_frame.grid_columnconfigure(1, weight=1)
    main_frame.grid_rowconfigure(0, weight=1)


    # ============================================================
    # LEFT PANEL - FUEL INFORMATION
    # ============================================================

    left_panel = tk.Frame(
        main_frame,
        bg=PANEL,
        width=350
    )

    left_panel.grid(
        row=0,
        column=0,
        sticky="nsew",
        padx=(0, 10)
    )

    left_panel.grid_propagate(False)


    fuel_title = tk.Label(
        left_panel,
        text="VEHICLE FUEL STATUS",
        font=("Arial", 15, "bold"),
        fg=WHITE,
        bg=PANEL
    )

    fuel_title.pack(pady=(20, 10))


    # -------------------- FUEL GAUGE ----------------------------

    gauge_canvas = tk.Canvas(
        left_panel,
        width=300,
        height=190,
        bg=PANEL,
        highlightthickness=0
    )

    gauge_canvas.pack(pady=5)

    # Background gauge arc

    gauge_canvas.create_arc(
        30, 20, 270, 260,
        start=0,
        extent=180,
        style="arc",
        outline=PANEL_LIGHT,
        width=22
    )

    # Fuel level arc

    gauge_canvas.create_arc(
        30, 20, 270, 260,
        start=0,
        extent=180 * (FUEL_PERCENT / 100),
        style="arc",
        outline=GREEN,
        width=22
    )

    # Fuel percentage

    gauge_canvas.create_text(
        150,
        105,
        text=f"{FUEL_PERCENT}%",
        font=("Arial", 34, "bold"),
        fill=WHITE
    )

    gauge_canvas.create_text(
        150,
        145,
        text="FUEL LEVEL",
        font=("Arial", 11, "bold"),
        fill=GRAY
    )


    # -------------------- GALLONS REMAINING --------------------

    gallons_label = tk.Label(
        left_panel,
        text=f"{GALLONS_REMAINING:.2f} GALLONS",
        font=("Arial", 21, "bold"),
        fg=GREEN,
        bg=PANEL
    )

    gallons_label.pack(pady=(0, 5))


    tank_label = tk.Label(
        left_panel,
        text=f"Tank Capacity: {TANK_CAPACITY:.1f} Gallons",
        font=("Arial", 11),
        fg=GRAY,
        bg=PANEL
    )

    tank_label.pack(pady=5)


    # -------------------- LOCATION INFORMATION -----------------

    location_title = tk.Label(
        left_panel,
        text="SIMULATED VEHICLE LOCATION",
        font=("Arial", 12, "bold"),
        fg=BLUE,
        bg=PANEL
    )

    location_title.pack(pady=(25, 5))


    location_label = tk.Label(
        left_panel,
        text="United Center\nChicago, Illinois",
        font=("Arial", 12),
        fg=WHITE,
        bg=PANEL,
        justify="center"
    )

    location_label.pack(pady=5)


    # -------------------- STATION LIST -------------------------

    station_title = tk.Label(
        left_panel,
        text="NEARBY GAS STATIONS",
        font=("Arial", 13, "bold"),
        fg=WHITE,
        bg=PANEL
    )

    station_title.pack(pady=(20, 10))


    station_buttons = []


    # -------------------- MAP REFERENCES -----------------------

    map_widget = None


    def center_on_station(station):

        map_widget.set_position(
            station["latitude"],
            station["longitude"]
        )

        map_widget.set_zoom(16)


    # Create station information buttons

    for station in stations:

        station_frame = tk.Frame(
            left_panel,
            bg=PANEL_LIGHT,
            padx=8,
            pady=7
        )

        station_frame.pack(
            fill="x",
            padx=12,
            pady=4
        )

        station_name = tk.Label(
            station_frame,
            text=station["name"],
            font=("Arial", 10, "bold"),
            fg=WHITE,
            bg=PANEL_LIGHT,
            anchor="w"
        )

        station_name.pack(fill="x")

        station_details = tk.Label(
            station_frame,
            text=(
                f"{station['distance']:.2f} miles away"
                f"   |   ${station['price']:.2f}/gal"
            ),
            font=("Arial", 9),
            fg=GREEN,
            bg=PANEL_LIGHT,
            anchor="w"
        )

        station_details.pack(fill="x")

        station_button = tk.Button(
            station_frame,
            text="CENTER MAP ON STATION",
            font=("Arial", 8, "bold"),
            fg=BACKGROUND,
            bg=BLUE,
            activebackground=GREEN,
            relief="flat",
            cursor="hand2",
            command=lambda s=station: center_on_station(s)
        )

        station_button.pack(
            fill="x",
            pady=(6, 0)
        )

        station_buttons.append(station_button)


    # ============================================================
    # RIGHT PANEL - EMBEDDED GPS MAP
    # ============================================================

    right_panel = tk.Frame(
        main_frame,
        bg=PANEL
    )

    right_panel.grid(
        row=0,
        column=1,
        sticky="nsew"
    )

    right_panel.grid_rowconfigure(1, weight=1)
    right_panel.grid_columnconfigure(0, weight=1)


    map_title = tk.Label(
        right_panel,
        text="INFOTECHCENTER GPS NAVIGATION",
        font=("Arial", 15, "bold"),
        fg=BLUE,
        bg=PANEL
    )

    map_title.grid(
        row=0,
        column=0,
        sticky="w",
        padx=15,
        pady=15
    )


    # -------------------- EMBEDDED MAP -------------------------

    map_widget = tkintermapview.TkinterMapView(
        right_panel,
        corner_radius=0
    )

    map_widget.grid(
        row=1,
        column=0,
        sticky="nsew",
        padx=10,
        pady=(0, 10)
    )

    # Set simulated starting position

    map_widget.set_position(
        START_LATITUDE,
        START_LONGITUDE
    )

    map_widget.set_zoom(14)


    # -------------------- VEHICLE MARKER -----------------------

    map_widget.set_marker(
        START_LATITUDE,
        START_LONGITUDE,
        text="YOUR VEHICLE - UNITED CENTER"
    )


    # -------------------- GAS STATION MARKERS ------------------

    for station in stations:

        map_widget.set_marker(
            station["latitude"],
            station["longitude"],
            text=(
                f"{station['name']}\n"
                f"${station['price']:.2f}/gallon"
            )
        )


    # -------------------- MAP CONTROLS -------------------------

    map_controls = tk.Frame(
        right_panel,
        bg=PANEL
    )

    map_controls.grid(
        row=2,
        column=0,
        sticky="ew",
        padx=10,
        pady=(0, 10)
    )

    map_controls.grid_columnconfigure(0, weight=1)


    def return_to_vehicle():

        map_widget.set_position(
            START_LATITUDE,
            START_LONGITUDE
        )

        map_widget.set_zoom(14)


    vehicle_button = tk.Button(
        map_controls,
        text="RETURN TO VEHICLE",
        font=("Arial", 10, "bold"),
        fg=BACKGROUND,
        bg=BLUE,
        activebackground=GREEN,
        relief="flat",
        cursor="hand2",
        command=return_to_vehicle
    )

    vehicle_button.pack(
        side="left",
        padx=5,
        pady=5
    )


    zoom_in_button = tk.Button(
        map_controls,
        text="ZOOM IN +",
        font=("Arial", 10, "bold"),
        fg=BACKGROUND,
        bg=GREEN,
        relief="flat",
        cursor="hand2",
        command=lambda: map_widget.set_zoom(
            map_widget.zoom + 1
        )
    )

    zoom_in_button.pack(
        side="left",
        padx=5,
        pady=5
    )


    zoom_out_button = tk.Button(
        map_controls,
        text="ZOOM OUT -",
        font=("Arial", 10, "bold"),
        fg=BACKGROUND,
        bg=ORANGE,
        relief="flat",
        cursor="hand2",
        command=lambda: map_widget.set_zoom(
            map_widget.zoom - 1
        )
    )

    zoom_out_button.pack(
        side="left",
        padx=5,
        pady=5
    )


    # -------------------- FOOTER --------------------------------

    footer = tk.Label(
        fuel_screen,
        text=(
            "GPS SIMULATION MODE | "
            "Starting Location: United Center, Chicago, IL | "
            "Fuel Prices Are Demonstration Data"
        ),
        font=("Arial", 9),
        fg=GRAY,
        bg=BACKGROUND
    )

    footer.pack(
        fill="x",
        pady=(0, 10)
    )
