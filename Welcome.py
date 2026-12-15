import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from urllib.request import urlopen
import json
import math
import threading

# ==========================================
# INFOTECHCENTER V2
# AUTOMOTIVE INFOTAINMENT SYSTEM
# ==========================================

window = tk.Tk()
window.title("InfoTechCenter V2")
window.configure(bg="#101923")

# Start in full-screen mode.
window.attributes("-fullscreen", True)

# F11 restores full-screen. Escape temporarily exits full-screen
# without closing the application.
window.bind("<F11>", lambda event: window.attributes("-fullscreen", True))
window.bind("<Escape>", lambda event: window.attributes("-fullscreen", False))


# ==========================================
# SYSTEM COLORS
# ==========================================

BACKGROUND = "#101923"
PANEL = "#192735"          # Tile and status bar color
PANEL_HOVER = "#223545"    # Tile color when the mouse is over it
BLUE = "#7DD3FC"
WHITE = "#FFFFFF"
GRAY = "#94A3B8"
GREEN = "#22C55E"
YELLOW = "#FACC15"
ORANGE = "#FB923C"
PURPLE = "#C084FC"
RED = "#EF4444"


# ==========================================
# DRIVER AND VEHICLE SETTINGS
# ==========================================

DRIVER_NAME = "Mr. Lange"  # Try changing this to your own name!
CAR_COLOR = "#1E293B"      # Car body color (dark graphite)
NEON_COLOR = BLUE          # Glow color. Try GREEN, PURPLE, ORANGE or RED

# Location used for the outside temperature (United Center, Chicago).
# These match the coordinates used in Weather.py and Fuel.py.
LATITUDE = 41.8807
LONGITUDE = -87.6742


# ==========================================
# SHARED CONTENT AREA
# ==========================================

main_frame = tk.Frame(window, bg=BACKGROUND)
main_frame.pack(fill="both", expand=True)

# These remember the "after" timers that keep the welcome screen
# moving, so we can stop them when we switch to another screen.
clock_after_id = None
car_after_id = None


def clear_screen():
    """Remove the current screen and stop its clock and car animation."""
    global clock_after_id, car_after_id

    if clock_after_id is not None:
        window.after_cancel(clock_after_id)
        clock_after_id = None

    if car_after_id is not None:
        window.after_cancel(car_after_id)
        car_after_id = None

    for widget in main_frame.winfo_children():
        widget.destroy()


# ==========================================
# FUEL SCREEN CONNECTION
# ==========================================

def open_fuel():
    """Load Fuel.py inside this application's existing window."""
    clear_screen()

    try:
        import Fuel
        Fuel.show_fuel(main_frame, show_welcome_screen)

    except Exception as error:
        messagebox.showerror(
            "Fuel System Error",
            "The Fuel screen could not be loaded.\n\n"
            "Check that Fuel.py is in the same folder as Welcome.py "
            "and that tkintermapview is installed.\n\n"
            f"Details: {error}"
        )
        show_welcome_screen()


# ==========================================
# WEATHER SCREEN CONNECTION
# ==========================================

def open_weather():
    """Load Weather.py inside this application's existing window."""
    clear_screen()

    try:
        import Weather
        Weather.show_weather(main_frame, show_welcome_screen)

    except Exception as error:
        messagebox.showerror(
            "Weather System Error",
            "The Weather screen could not be loaded.\n\n"
            "Check that Weather.py is in the same folder as Welcome.py.\n\n"
            f"Details: {error}"
        )
        show_welcome_screen()


# ==========================================
# MUSIC SCREEN CONNECTION
# ==========================================

def open_music():
    """Load Music.py, or show a 'coming soon' screen until it is built."""
    clear_screen()

    try:
        import Music

        # Music.py is still being built. Once it has a show_music()
        # function, this will load it automatically.
        if hasattr(Music, "show_music"):
            Music.show_music(main_frame, show_welcome_screen)
        else:
            show_coming_soon("MUSIC", "🎵")

    except Exception as error:
        messagebox.showerror(
            "Music System Error",
            "The Music screen could not be loaded.\n\n"
            "Check that Music.py is in the same folder as Welcome.py.\n\n"
            f"Details: {error}"
        )
        show_welcome_screen()


# ==========================================
# VIDEO SCREEN CONNECTION
# ==========================================

def open_video():
    """Load Video.py inside this application's existing window."""
    clear_screen()

    try:
        import Video
        Video.show_video(main_frame, show_welcome_screen)

    except Exception as error:
        messagebox.showerror(
            "Video System Error",
            "The Video screen could not be loaded.\n\n"
            "Check that Video.py is in the same folder as Welcome.py.\n\n"
            f"Details: {error}"
        )
        show_welcome_screen()


def show_coming_soon(app_name, icon):
    """A placeholder screen for apps the students haven't built yet."""
    soon_frame = tk.Frame(main_frame, bg=BACKGROUND)
    soon_frame.pack(fill="both", expand=True)

    tk.Label(
        soon_frame,
        text=icon,
        font=("Arial", 60),
        fg=PURPLE,
        bg=BACKGROUND
    ).pack(pady=(120, 10))

    tk.Label(
        soon_frame,
        text=f"{app_name} IS COMING SOON",
        font=("Arial", 28, "bold"),
        fg=WHITE,
        bg=BACKGROUND
    ).pack(pady=10)

    tk.Label(
        soon_frame,
        text="Our engineering team is still building this screen.",
        font=("Arial", 15),
        fg=GRAY,
        bg=BACKGROUND
    ).pack(pady=5)

    tk.Button(
        soon_frame,
        text="⌂  HOME",
        font=("Arial", 15, "bold"),
        fg=WHITE,
        bg="#344454",
        activebackground="#455A70",
        activeforeground=WHITE,
        width=14,
        height=2,
        relief="flat",
        cursor="hand2",
        command=show_welcome_screen
    ).pack(pady=40)


# ==========================================
# SYSTEM BOOT SCREEN
# ==========================================

boot_frame = tk.Frame(main_frame, bg=BACKGROUND)
boot_frame.pack(fill="both", expand=True)

# ----- Spinning ring logo -----
RING_SIZE = 150

ring_canvas = tk.Canvas(
    boot_frame,
    width=RING_SIZE,
    height=RING_SIZE,
    bg=BACKGROUND,
    highlightthickness=0
)
ring_canvas.pack(pady=(40, 10))

# Dim circle behind the spinning arcs
ring_canvas.create_oval(10, 10, 140, 140, outline="#1E293B", width=6)

# Two arcs that spin in opposite directions
outer_arc = ring_canvas.create_arc(
    10, 10, 140, 140,
    start=0, extent=100, style="arc",
    outline=BLUE, width=6
)
inner_arc = ring_canvas.create_arc(
    28, 28, 122, 122,
    start=180, extent=70, style="arc",
    outline=PURPLE, width=4
)

ring_canvas.create_text(75, 75, text="ITC", font=("Arial", 28, "bold"), fill=BLUE)

# ----- Title (typed one letter at a time) -----
boot_title = tk.Label(
    boot_frame,
    text="",
    font=("Courier", 30, "bold"),
    fg=BLUE,
    bg=BACKGROUND
)
boot_title.pack(pady=(5, 0))

boot_version = tk.Label(
    boot_frame,
    text="V.2.0  //  VEHICLE OPERATING SYSTEM",
    font=("Courier", 12),
    fg=GRAY,
    bg=BACKGROUND
)
boot_version.pack(pady=(0, 15))

# ----- Segmented progress bar -----
# 20 small blocks that light up one by one, like a futuristic meter.
SEGMENTS = 20
SEGMENT_WIDTH = 18
SEGMENT_GAP = 3

progress_bar = tk.Canvas(
    boot_frame,
    width=SEGMENTS * (SEGMENT_WIDTH + SEGMENT_GAP),
    height=16,
    bg=BACKGROUND,
    highlightthickness=0
)
progress_bar.pack()

progress_segments = []
for number in range(SEGMENTS):
    x = number * (SEGMENT_WIDTH + SEGMENT_GAP)
    segment = progress_bar.create_rectangle(
        x, 0, x + SEGMENT_WIDTH, 16,
        fill="#1E293B",
        outline=""
    )
    progress_segments.append(segment)

boot_percent = tk.Label(
    boot_frame,
    text="0%",
    font=("Courier", 14, "bold"),
    fg=BLUE,
    bg=BACKGROUND
)
boot_percent.pack(pady=(6, 10))

# ----- System check log -----
# Each check appears when the progress bar reaches its percent.
SYSTEM_CHECKS = [
    (10, "Loading core system"),
    (25, "Connecting GPS module"),
    (40, "Fuel sensors"),
    (55, "Weather satellite link"),
    (70, "Audio system"),
    (85, "Safety systems"),
]

check_log = tk.Frame(boot_frame, bg=BACKGROUND)
check_log.pack()

boot_message = tk.Label(
    boot_frame,
    text="SYSTEM BOOTING UP...",
    font=("Courier", 16, "bold"),
    fg=WHITE,
    bg=BACKGROUND
)
boot_message.pack(pady=15)


def add_check_line(text):
    """Add one '[ OK ] Something' line to the system check log."""
    row = tk.Frame(check_log, bg=BACKGROUND)
    row.pack(anchor="w")

    tk.Label(
        row, text="[ OK ]", font=("Courier", 12, "bold"),
        fg=GREEN, bg=BACKGROUND
    ).pack(side="left")

    tk.Label(
        row, text=f" {text}", font=("Courier", 12),
        fg=GRAY, bg=BACKGROUND
    ).pack(side="left")


# ==========================================
# BOOT ANIMATIONS
# ==========================================

ring_angle = 0
title_text = "INFOTECHCENTER"
letters_shown = 0


def spin_ring():
    """Rotate the two arcs around the logo."""
    global ring_angle

    # Stop once the boot screen has been removed.
    if not boot_frame.winfo_exists():
        return

    ring_angle = (ring_angle + 8) % 360
    ring_canvas.itemconfig(outer_arc, start=ring_angle)
    ring_canvas.itemconfig(inner_arc, start=-ring_angle * 1.5)

    window.after(30, spin_ring)


def type_title():
    """Show the title one more letter at a time, with a blinking cursor."""
    global letters_shown

    if letters_shown < len(title_text):
        letters_shown += 1
        boot_title.config(text=title_text[:letters_shown] + "_")
        window.after(80, type_title)
    else:
        boot_title.config(text=title_text)


boot_progress = 0


def boot_system():
    global boot_progress

    boot_progress += 1

    # Light up the right number of segments.
    segments_lit = int(SEGMENTS * boot_progress / 100)
    for number in range(segments_lit):
        progress_bar.itemconfig(progress_segments[number], fill=BLUE)

    boot_percent.config(text=f"{boot_progress}%")

    # Show a system check line when we reach its percent.
    for percent, text in SYSTEM_CHECKS:
        if boot_progress == percent:
            add_check_line(text)

    if boot_progress < 100:
        window.after(35, boot_system)
    else:
        boot_message.config(text="ALL SYSTEMS ONLINE", fg=GREEN)
        window.after(1500, show_seatbelt_reminder)


# ==========================================
# SEATBELT SAFETY REMINDER
# ==========================================

def show_seatbelt_reminder():
    boot_frame.destroy()

    safety_frame = tk.Frame(main_frame, bg=BACKGROUND)
    safety_frame.pack(fill="both", expand=True)

    tk.Label(
        safety_frame,
        text="INFOTECHCENTER",
        font=("Arial", 22, "bold"),
        fg=BLUE,
        bg=BACKGROUND
    ).pack(pady=(65, 15))

    tk.Label(
        safety_frame,
        text="!",
        font=("Arial", 55, "bold"),
        fg=YELLOW,
        bg=BACKGROUND
    ).pack(pady=5)

    tk.Label(
        safety_frame,
        text="SAFETY REMINDER",
        font=("Arial", 25, "bold"),
        fg=YELLOW,
        bg=BACKGROUND
    ).pack(pady=10)

    tk.Label(
        safety_frame,
        text="PLEASE FASTEN YOUR SEATBELT!",
        font=("Arial", 24, "bold"),
        fg=WHITE,
        bg=BACKGROUND
    ).pack(pady=15)

    tk.Label(
        safety_frame,
        text="Your safety is important. Enjoy the journey!",
        font=("Arial", 15),
        fg=GRAY,
        bg=BACKGROUND
    ).pack(pady=5)

    # Continue automatically after four seconds.
    window.after(4000, show_welcome_screen)


# ==========================================
# OUTSIDE TEMPERATURE
# ==========================================
# Downloading from the internet can take a few seconds, so we do it
# in a background thread. The thread only saves the answer in
# outside_temperature. The clock (which runs every second) reads it
# and shows it on screen, so the screen never freezes.

outside_temperature = "--°F"


def download_temperature():
    """Runs in the background: ask Open-Meteo for the current temperature."""
    global outside_temperature

    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={LATITUDE}&longitude={LONGITUDE}"
        "&current=temperature_2m&temperature_unit=fahrenheit"
    )

    try:
        with urlopen(url, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
        temperature = round(data["current"]["temperature_2m"])
        outside_temperature = f"{temperature}°F"
    except Exception:
        outside_temperature = "--°F"   # No internet? Just show dashes.


def start_temperature_download():
    threading.Thread(target=download_temperature, daemon=True).start()


# ==========================================
# GREETING AND CLOCK
# ==========================================

def get_greeting():
    """Pick a greeting based on the time of day."""
    hour = datetime.now().hour

    if hour < 12:
        return f"Good morning, {DRIVER_NAME}!"
    elif hour < 17:
        return f"Good afternoon, {DRIVER_NAME}!"
    else:
        return f"Good evening, {DRIVER_NAME}!"


def update_clock():
    global clock_after_id

    current_time = datetime.now()

    # strftime gives "09:05 AM". lstrip("0") removes the leading zero
    # so it looks like a real car clock: "9:05 AM".
    time_string = current_time.strftime("%I:%M %p").lstrip("0")
    date_string = current_time.strftime("%A, %B %d")

    clock_label.config(text=time_string)
    date_label.config(text=date_string)
    temperature_label.config(text=f"🌡 {outside_temperature}")
    greeting_label.config(text=get_greeting())

    clock_after_id = window.after(1000, update_clock)


# ==========================================
# FUTURISTIC CAR DRAWING
# ==========================================
# The car is drawn with shapes on a Canvas: polygons, ovals and lines.
# Canvas coordinates start at (0, 0) in the TOP-LEFT corner.
# x gets bigger going right, y gets bigger going DOWN.
# Sharp corners (no smooth=True) and glowing neon outlines give it
# a high-tech, concept-car look.

CAR_WIDTH = 620
CAR_HEIGHT = 230
ROAD_Y = 200            # Where the road line is drawn
WHEEL_RADIUS = 30
REAR_WHEEL = (165, 168)     # (x, y) center of the back wheel
FRONT_WHEEL = (470, 168)    # (x, y) center of the front wheel

wheel_angle = 0


def draw_sports_car(canvas):
    """Draw the futuristic car and road. Returns the parts that will move."""

    # ----- Glowing road -----
    canvas.create_line(0, ROAD_Y, CAR_WIDTH, ROAD_Y, fill=NEON_COLOR, width=2)

    road_stripes = []
    for x in range(0, CAR_WIDTH + 80, 80):
        stripe = canvas.create_line(
            x, ROAD_Y + 14, x + 40, ROAD_Y + 14,
            fill="#1E4A5F", width=3
        )
        road_stripes.append(stripe)

    # ----- Speed lines behind the car -----
    for y, length, color in [(110, 60, NEON_COLOR), (130, 90, PURPLE),
                             (150, 45, NEON_COLOR)]:
        canvas.create_line(
            50 - length, y, 50, y,
            fill=color, width=3, capstyle="round"
        )

    # ----- Underglow (layers of ovals, darkest on the outside) -----
    canvas.create_oval(50, 178, 610, 206, fill="#0B2530", outline="")
    canvas.create_oval(110, 184, 550, 200, fill="#11475C", outline="")
    canvas.create_oval(200, 188, 460, 196, fill="#1D6F8C", outline="")

    # ----- Car body (sharp wedge shape) -----
    canvas.create_polygon(
        62, 165,    # rear bottom
        58, 112,    # top of the tail
        120, 100,   # rear deck
        235, 92,    # back of the canopy
        330, 62,    # roof (back)
        385, 64,    # roof (front)
        465, 98,    # bottom of windshield
        595, 128,   # nose tip
        588, 148,   # front splitter
        555, 165,   # front bottom
        fill=CAR_COLOR,
        outline=NEON_COLOR,
        width=2
    )

    # ----- Glass canopy -----
    canvas.create_polygon(
        250, 92, 332, 68, 382, 70, 450, 98,
        fill="#0B3B52", outline=NEON_COLOR, width=1
    )
    # Reflection line on the glass
    canvas.create_line(300, 86, 340, 74, fill="#5FB3D3", width=2)

    # ----- Body lines and neon side strip -----
    canvas.create_line(120, 118, 470, 112, 585, 130, fill="#334155", width=2)
    canvas.create_line(95, 150, 560, 150, fill=NEON_COLOR, width=3)
    canvas.create_line(110, 156, 540, 156, fill=PURPLE, width=1)

    # Model name on the door
    canvas.create_text(318, 134, text="ITC-2", fill=NEON_COLOR,
                       font=("Arial", 11, "bold"))

    # ----- LED light bars -----
    canvas.create_line(515, 117, 592, 130, fill=WHITE, width=4)   # headlight
    canvas.create_line(60, 116, 112, 106, fill=RED, width=4)      # tail light

    # Rear diffuser fins
    for x in [72, 84, 96]:
        canvas.create_line(x, 152, x, 165, fill="#334155", width=2)

    # ----- Wheels -----
    for (x, y) in [REAR_WHEEL, FRONT_WHEEL]:
        r = WHEEL_RADIUS
        canvas.create_oval(x - r - 6, y - r - 6, x + r + 6, y + r + 6,
                           fill=BACKGROUND, outline="")          # wheel well
        canvas.create_arc(x - r - 6, y - r - 6, x + r + 6, y + r + 6,
                          start=0, extent=180, style="arc",
                          outline=NEON_COLOR, width=2)          # glowing arch
        canvas.create_oval(x - r, y - r, x + r, y + r,
                           fill="#05080C", outline="#1F2937", width=2)  # tire
        canvas.create_oval(x - 20, y - 20, x + 20, y + 20,
                           fill="#0F172A", outline=NEON_COLOR, width=2)  # neon rim

    # Spokes (5 per wheel). These will spin, so we save them.
    spokes = []
    for center in [REAR_WHEEL, FRONT_WHEEL]:
        for spoke_number in range(5):
            spoke = canvas.create_line(0, 0, 0, 0, fill=NEON_COLOR, width=2)
            spokes.append((spoke, center, spoke_number))

    # Hub caps drawn last so they sit on top of the spokes
    for (x, y) in [REAR_WHEEL, FRONT_WHEEL]:
        canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill=NEON_COLOR, outline="")

    return road_stripes, spokes


def animate_car(canvas, road_stripes, spokes):
    """Spin the wheels and slide the road stripes to make the car 'drive'."""
    global wheel_angle, car_after_id

    # Move each road stripe to the left. When it goes off the left edge,
    # jump it back to the right side so the road never ends.
    road_length = len(road_stripes) * 80    # stripes are 80 pixels apart

    for stripe in road_stripes:
        canvas.move(stripe, -8, 0)
        x1, y1, x2, y2 = canvas.coords(stripe)
        if x2 < 0:
            canvas.move(stripe, road_length, 0)

    # Spin the spokes. Each spoke is 72 degrees apart (360 / 5).
    wheel_angle = (wheel_angle + 15) % 360

    for spoke, (x, y), spoke_number in spokes:
        angle = math.radians(wheel_angle + spoke_number * 72)
        end_x = x + 17 * math.cos(angle)
        end_y = y + 17 * math.sin(angle)
        canvas.coords(spoke, x, y, end_x, end_y)

    car_after_id = window.after(40, animate_car, canvas, road_stripes, spokes)


# ==========================================
# APP TILES
# ==========================================

def make_app_tile(parent, icon, title, subtitle, accent_color, command):
    """
    Build one big touch-friendly tile for the home screen.

    To add a new app, call this function one more time, for example:
        make_app_tile(tile_row, "🗺", "MAPS", "Navigation", GREEN, open_maps)
    """
    tile = tk.Frame(parent, bg=PANEL, cursor="hand2")

    # Colored strip across the top of the tile
    accent = tk.Frame(tile, bg=accent_color, height=5)
    accent.pack(fill="x")

    icon_label = tk.Label(tile, text=icon, font=("Arial", 34),
                          fg=accent_color, bg=PANEL)
    icon_label.pack(pady=(14, 2))

    title_label = tk.Label(tile, text=title, font=("Arial", 17, "bold"),
                           fg=WHITE, bg=PANEL)
    title_label.pack()

    subtitle_label = tk.Label(tile, text=subtitle, font=("Arial", 11),
                              fg=GRAY, bg=PANEL)
    subtitle_label.pack(pady=(2, 16))

    # The tile is made of several widgets, so every part needs to
    # react to clicks and to the mouse moving over it.
    parts = [tile, icon_label, title_label, subtitle_label]

    def on_enter(event):
        for part in parts:
            part.config(bg=PANEL_HOVER)

    def on_leave(event):
        for part in parts:
            part.config(bg=PANEL)

    for part in parts:
        part.bind("<Button-1>", lambda event: command())
        part.bind("<Enter>", on_enter)
        part.bind("<Leave>", on_leave)

    return tile


# ==========================================
# WELCOME SCREEN
# ==========================================

def show_welcome_screen():
    clear_screen()
    start_temperature_download()

    welcome_frame = tk.Frame(main_frame, bg=BACKGROUND)
    welcome_frame.pack(fill="both", expand=True)

    global clock_label, date_label, temperature_label, greeting_label

    # ---------- TOP STATUS BAR ----------
    status_bar = tk.Frame(welcome_frame, bg=PANEL)
    status_bar.pack(side="top", fill="x")

    # Left side: system name
    tk.Label(
        status_bar,
        text="INFOTECHCENTER  V.2.0",
        font=("Arial", 13, "bold"),
        fg=BLUE,
        bg=PANEL
    ).pack(side="left", padx=20, pady=12)

    # Right side: outside temperature
    temperature_label = tk.Label(
        status_bar,
        text="🌡 --°F",
        font=("Arial", 15, "bold"),
        fg=WHITE,
        bg=PANEL
    )
    temperature_label.pack(side="right", padx=20)

    # Middle: time and date
    clock_box = tk.Frame(status_bar, bg=PANEL)
    clock_box.pack(expand=True)

    clock_label = tk.Label(
        clock_box,
        text="",
        font=("Arial", 22, "bold"),
        fg=WHITE,
        bg=PANEL
    )
    clock_label.pack(side="left", padx=10)

    date_label = tk.Label(
        clock_box,
        text="",
        font=("Arial", 13),
        fg=GRAY,
        bg=PANEL
    )
    date_label.pack(side="left", padx=10)

    # ---------- APP TILES (bottom) ----------
    tile_row = tk.Frame(welcome_frame, bg=BACKGROUND)
    tile_row.pack(side="bottom", fill="x", padx=30, pady=25)

    tiles = [
        make_app_tile(tile_row, "⛽", "FUEL", "Gas stations nearby", GREEN, open_fuel),
        make_app_tile(tile_row, "🌦", "WEATHER", "Forecast and radar", BLUE, open_weather),
        make_app_tile(tile_row, "🎵", "MUSIC", "Free radio stations", PURPLE, open_music),
        make_app_tile(tile_row, "🎬", "VIDEO", "Car videos", ORANGE, open_video),
    ]

    # Place the tiles side by side. weight=1 makes every column
    # share the extra space, and uniform="tiles" keeps them all the
    # exact same width.
    for column, tile in enumerate(tiles):
        tile.grid(row=0, column=column, sticky="nsew", padx=10)
        tile_row.columnconfigure(column, weight=1, uniform="tiles")

    # ---------- GREETING AND CAR (middle) ----------
    middle = tk.Frame(welcome_frame, bg=BACKGROUND)
    middle.pack(expand=True)

    greeting_label = tk.Label(
        middle,
        text=get_greeting(),
        font=("Arial", 34, "bold"),
        fg=WHITE,
        bg=BACKGROUND
    )
    greeting_label.pack(pady=(10, 2))

    tk.Label(
        middle,
        text="Welcome aboard. Enjoy the journey!",
        font=("Arial", 16),
        fg=BLUE,
        bg=BACKGROUND
    ).pack()

    car_canvas = tk.Canvas(
        middle,
        width=CAR_WIDTH,
        height=CAR_HEIGHT,
        bg=BACKGROUND,
        highlightthickness=0
    )
    car_canvas.pack(pady=(10, 0))

    road_stripes, spokes = draw_sports_car(car_canvas)

    update_clock()
    animate_car(car_canvas, road_stripes, spokes)


# ==========================================
# START APPLICATION
# ==========================================

window.after(100, spin_ring)
window.after(100, type_title)
window.after(500, boot_system)
window.mainloop()
