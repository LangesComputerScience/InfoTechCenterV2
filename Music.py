"""
INFOTECHCENTER V2 - MUSIC CENTER

This screen is designed to open inside Welcome.py's existing Tkinter window.
It works like a car radio with "stations". Every song is free and legal to
use because it comes from Kevin MacLeod's royalty-free library at
incompetech.com, which is licensed under Creative Commons Attribution 4.0
(CC BY 4.0). "Attribution" means we MUST give credit to the artist, so the
screen always shows the song title, artist and license at the bottom.

How it works:
  1. We download incompetech's free song list (a JSON file) once.
  2. Each station picks songs whose "feel" matches it (Driving, Relaxed...).
  3. When you press play, the MP3 is downloaded into a "music_cache" folder
     next to this file, then played with pygame. Songs you've already
     heard play instantly next time, even without internet.
  4. Put your own .mp3 / .ogg / .wav files in a "MyMusic" folder next to
     this file and they show up on the MY MUSIC station.

Install the audio package once:
    pip install pygame

Music keeps playing when you go back HOME, just like a real car stereo.
"""

import tkinter as tk
from urllib.request import Request, urlopen
from urllib.parse import quote
import json
import math
import os
import queue
import random
import threading

# pygame plays the audio. The screen still opens (with instructions)
# if it is not installed yet.
try:
    os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"   # hide pygame's hello text
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False


# ============================================================
# DESIGN (same dark palette as Weather.py and Welcome.py)
# ============================================================

BACKGROUND = "#101923"
PANEL = "#192735"
PANEL_LIGHT = "#223545"
BLUE = "#7DD3FC"
WHITE = "#FFFFFF"
GRAY = "#A7B5C2"
GREEN = "#4ADE80"
YELLOW = "#FBBF24"
RED = "#FB7185"
PURPLE = "#C084FC"
ORANGE = "#FB923C"
PINK = "#F472B6"

FONT = "Arial"


# ============================================================
# MUSIC SOURCE AND SETTINGS
# ============================================================

ARTIST = "Kevin MacLeod"
CATALOG_URL = "https://incompetech.com/music/royalty-free/pieces.json"
MP3_BASE_URL = "https://incompetech.com/music/royalty-free/mp3-royaltyfree/"
LICENSE_TEXT = "Licensed under Creative Commons: By Attribution 4.0"
USER_AGENT = "InfoTechCenterV2 Music Player (student project)"

# Folders live next to this Music.py file.
APP_FOLDER = os.path.dirname(os.path.abspath(__file__))
CACHE_FOLDER = os.path.join(APP_FOLDER, "music_cache")
MY_MUSIC_FOLDER = os.path.join(APP_FOLDER, "MyMusic")

TRACKS_PER_STATION = 25        # How many songs each station shuffles in
MAX_SONG_SECONDS = 8 * 60      # Skip very long pieces (over 8 minutes)

# Each station: (name, icon, color, "feel" words to look for).
# Try adding your own station! Feel words you can use include:
# driving, action, bright, bouncy, uplifting, humorous, relaxed, calming,
# mysterious, suspenseful, epic, somber, dark.
STATIONS = [
    ("DRIVE",    "🏁", BLUE,   ["driving", "action", "intense"]),
    ("CHILL",    "🌙", GREEN,  ["relaxed", "calming", "peaceful", "mellow"]),
    ("HAPPY",    "☀",  YELLOW, ["bright", "bouncy", "uplifting", "humorous"]),
    ("MYSTERY",  "🕵", PURPLE, ["mysterious", "suspenseful", "eerie"]),
    ("EPIC",     "⚔",  ORANGE, ["epic", "grand"]),
    ("MY MUSIC", "💾", PINK,   None),    # None means "use the MyMusic folder"
]

# If the song list can't be downloaded (and was never saved before),
# these well-known Kevin MacLeod songs are used instead.
BACKUP_SONGS = [
    {"title": "Sneaky Snitch", "filename": "Sneaky Snitch.mp3",
     "length": "00:02:16", "feel": "Mysterious, Humorous"},
    {"title": "Monkeys Spinning Monkeys",
     "filename": "Monkeys Spinning Monkeys.mp3",
     "length": "00:02:05", "feel": "Bright, Bouncy, Humorous"},
    {"title": "Fluffing a Duck", "filename": "Fluffing a Duck.mp3",
     "length": "00:01:24", "feel": "Bouncy, Humorous"},
    {"title": "Local Forecast - Elevator",
     "filename": "Local Forecast - Elevator.mp3",
     "length": "00:03:02", "feel": "Relaxed, Calming"},
    {"title": "Carefree", "filename": "Carefree.mp3",
     "length": "00:03:23", "feel": "Bright, Uplifting"},
    {"title": "Investigations", "filename": "Investigations.mp3",
     "length": "00:02:44", "feel": "Mysterious, Suspenseful"},
    {"title": "Hyperfun", "filename": "Hyperfun.mp3",
     "length": "00:02:36", "feel": "Driving, Bright"},
]


# ============================================================
# SMALL HELPER FUNCTIONS
# ============================================================

def length_to_seconds(text):
    """Turn '00:03:25' (or '3:25') into 205 seconds."""
    try:
        seconds = 0
        for part in str(text).split(":"):
            seconds = seconds * 60 + int(part)
        return seconds
    except ValueError:
        return 0


def format_time(seconds):
    """Turn 205 seconds into '3:25' for the screen."""
    seconds = max(0, int(seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"


def make_song(title, filename, seconds, feel="", path=None):
    """Every song in this program is a dictionary with the same keys."""
    return {
        "title": title,
        "filename": filename,
        "seconds": seconds,
        "feel": str(feel).lower(),
        "path": path,              # Only MyMusic songs already have a path
    }


# ============================================================
# DOWNLOADING (these run in background threads)
# ============================================================

def download_bytes(url, timeout=30):
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=timeout) as response:
        return response.read()


def load_catalog():
    """
    Get incompetech's list of songs. Order of attempts:
      1. Download a fresh copy (and save it for next time)
      2. Use the copy we saved last time
      3. Use the small BACKUP_SONGS list
    """
    os.makedirs(CACHE_FOLDER, exist_ok=True)
    saved_copy = os.path.join(CACHE_FOLDER, "pieces.json")
    pieces = None

    try:
        raw = download_bytes(CATALOG_URL)
        pieces = json.loads(raw.decode("utf-8"))
        with open(saved_copy, "wb") as file:
            file.write(raw)
    except Exception:
        try:
            with open(saved_copy, "r", encoding="utf-8") as file:
                pieces = json.load(file)
        except Exception:
            pieces = BACKUP_SONGS

    catalog = []
    for piece in pieces:
        filename = piece.get("filename") or ""
        seconds = length_to_seconds(piece.get("length", "0"))
        # Keep only MP3s with a sensible length.
        if filename.lower().endswith(".mp3") and 0 < seconds <= MAX_SONG_SECONDS:
            catalog.append(make_song(
                piece.get("title") or filename[:-4],
                filename,
                seconds,
                piece.get("feel", ""),
            ))
    return catalog


def find_my_music():
    """List the songs students put into the MyMusic folder."""
    os.makedirs(MY_MUSIC_FOLDER, exist_ok=True)
    songs = []
    for filename in sorted(os.listdir(MY_MUSIC_FOLDER)):
        if filename.lower().endswith((".mp3", ".ogg", ".wav")):
            path = os.path.join(MY_MUSIC_FOLDER, filename)
            title = os.path.splitext(filename)[0]
            songs.append(make_song(title, filename, 0, "", path))
    return songs


def get_song_file(song):
    """
    Return a file on this computer for the song, downloading it if needed.
    Downloads go into music_cache, so each song only downloads once.
    """
    if song["path"]:
        return song["path"]

    os.makedirs(CACHE_FOLDER, exist_ok=True)
    saved_file = os.path.join(CACHE_FOLDER, song["filename"])
    if os.path.exists(saved_file) and os.path.getsize(saved_file) > 0:
        return saved_file

    # Spaces etc. in the filename must be encoded for a URL ("%20").
    audio = download_bytes(MP3_BASE_URL + quote(song["filename"]), timeout=60)

    # Write to a temporary name first, then rename, so a half-finished
    # download never looks like a complete song.
    temp_file = f"{saved_file}.{threading.get_ident()}.part"
    with open(temp_file, "wb") as file:
        file.write(audio)
    os.replace(temp_file, saved_file)
    return saved_file


def songs_for_station(catalog, feel_words):
    """Pick a shuffled list of songs whose feel matches the station."""
    if feel_words is None:
        return find_my_music()

    matches = [
        song for song in catalog
        if any(word in song["feel"] for word in feel_words)
    ]
    # If nothing matched, just use the whole library so the radio still plays.
    if not matches:
        matches = list(catalog)

    random.shuffle(matches)
    return matches[:TRACKS_PER_STATION]


# ============================================================
# THE PLAYER (lives at module level so music keeps playing
# after we leave this screen)
# ============================================================

player = {
    "catalog": None,          # All songs, once downloaded
    "station": None,          # Index into STATIONS
    "playlist": [],           # Songs on the current station
    "playlist_version": 0,    # Goes up each time the playlist changes
    "index": 0,               # Which song in the playlist
    "status": "stopped",      # stopped, loading, playing or paused
    "start_offset": 0.0,      # Where in the song (seconds) play started
    "volume": 0.7,
    "message": "",            # Status text for the screen
    "load_id": 0,             # Lets us ignore old, slow downloads
    "pending_station": None,  # Station picked before the catalog arrived
    "watcher_started": False,
    "audio_ready": False,
}

# Background threads must not touch Tkinter or pygame directly.
# Instead they drop messages into this queue, and watcher() (which runs on
# the main thread) picks them up. Same idea as the temperature in Welcome.py.
messages = queue.Queue()


def start_audio():
    """Turn on pygame's mixer once. Returns an error message or None."""
    if player["audio_ready"]:
        return None
    try:
        pygame.mixer.init()
        player["audio_ready"] = True
        return None
    except Exception as error:
        return str(error)


def request_catalog():
    """Download the song list in the background."""
    player["message"] = "Loading music library..."

    def worker():
        messages.put(("catalog", load_catalog()))

    threading.Thread(target=worker, daemon=True).start()


def choose_station(station_index):
    """Switch to a station and start its first song."""
    feel_words = STATIONS[station_index][3]
    player["station"] = station_index

    # Internet stations need the catalog first.
    if feel_words is not None and player["catalog"] is None:
        player["pending_station"] = station_index
        return

    player["playlist"] = songs_for_station(player["catalog"] or [], feel_words)
    player["playlist_version"] += 1

    if player["playlist"]:
        play_song(0)
    else:
        stop()
        player["message"] = "MyMusic folder is empty. Add .mp3 files to it!"


def play_song(index):
    """Get the song file ready in the background, then play it."""
    if not player["playlist"]:
        return

    player["index"] = index % len(player["playlist"])
    player["load_id"] += 1
    my_load_id = player["load_id"]
    song = player["playlist"][player["index"]]

    pygame.mixer.music.stop()
    player["status"] = "loading"
    player["message"] = f"Loading {song['title']}..."

    def worker():
        try:
            messages.put(("ready", my_load_id, get_song_file(song)))
        except Exception as error:
            messages.put(("error", my_load_id, str(error)))

    threading.Thread(target=worker, daemon=True).start()


def start_playback(path):
    """Called on the main thread once the MP3 is on this computer."""
    song = player["playlist"][player["index"]]
    try:
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(player["volume"])
        pygame.mixer.music.play()
    except Exception as error:
        player["status"] = "stopped"
        player["message"] = f"Could not play this song: {error}"
        return

    player["status"] = "playing"
    player["start_offset"] = 0.0
    player["message"] = ""

    # MyMusic songs don't have a length yet, so measure it.
    if song["seconds"] == 0:
        try:
            song["seconds"] = pygame.mixer.Sound(path).get_length()
        except Exception:
            pass

    # Download the next song early so it starts instantly.
    next_song = player["playlist"][(player["index"] + 1) % len(player["playlist"])]

    def prefetch():
        try:
            get_song_file(next_song)
        except Exception:
            pass   # Not a problem: it will try again when it's needed.

    threading.Thread(target=prefetch, daemon=True).start()


def toggle_pause():
    if player["status"] == "playing":
        pygame.mixer.music.pause()
        player["status"] = "paused"
    elif player["status"] == "paused":
        pygame.mixer.music.unpause()
        player["status"] = "playing"
    elif player["status"] == "stopped":
        # Nothing playing yet: start the first station.
        if player["station"] is None:
            choose_station(0)
        else:
            play_song(player["index"])


def next_song():
    play_song(player["index"] + 1)


def previous_song():
    # Like a real stereo: after 3 seconds, "back" restarts the song.
    if elapsed_seconds() > 3:
        seek_to(0)
    else:
        play_song(player["index"] - 1)


def stop():
    pygame.mixer.music.stop()
    player["status"] = "stopped"


def elapsed_seconds():
    """How far into the current song we are."""
    if player["status"] not in ("playing", "paused"):
        return 0
    # get_pos() counts milliseconds since play() was called, so we add the
    # spot we jumped to when seeking.
    return player["start_offset"] + max(0, pygame.mixer.music.get_pos()) / 1000


def seek_to(seconds):
    """Jump to a spot in the song (works for MP3 and OGG)."""
    if player["status"] not in ("playing", "paused"):
        return
    was_paused = player["status"] == "paused"
    try:
        pygame.mixer.music.play(start=seconds)
        player["start_offset"] = seconds
        player["status"] = "playing"
        if was_paused:
            pygame.mixer.music.pause()
            player["status"] = "paused"
    except Exception:
        player["message"] = "This song type can't jump ahead."


def set_volume(value):
    player["volume"] = float(value) / 100
    if player["audio_ready"]:
        pygame.mixer.music.set_volume(player["volume"])


def current_song():
    if player["playlist"] and player["status"] != "stopped":
        return player["playlist"][player["index"]]
    return None


def watcher(window):
    """
    Runs every 0.3 seconds for as long as the app is open (even on other
    screens). It reads messages from background threads and moves on to
    the next song when one finishes.
    """
    while not messages.empty():
        message = messages.get()

        if message[0] == "catalog":
            player["catalog"] = message[1]
            player["message"] = f"{len(message[1])} free songs ready"
            if player["pending_station"] is not None:
                station = player["pending_station"]
                player["pending_station"] = None
                choose_station(station)

        elif message[0] == "ready" and message[1] == player["load_id"]:
            start_playback(message[2])

        elif message[0] == "error" and message[1] == player["load_id"]:
            player["status"] = "stopped"
            player["message"] = "Song download failed. Check internet, then press ▶."

    # get_busy() is False when a song ends. (It's also False while paused,
    # which is why we only check when status is "playing".)
    if player["status"] == "playing" and not pygame.mixer.music.get_busy():
        next_song()

    window.after(300, watcher, window)


# ============================================================
# MUSIC SCREEN
# ============================================================

def make_button(parent, text, command, size=10, width=None):
    """A flat dark button that matches the HOME button in Weather.py."""
    button = tk.Button(
        parent,
        text=text,
        font=(FONT, size, "bold"),
        fg=WHITE,
        bg="#344454",
        activebackground="#455A70",
        activeforeground=WHITE,
        relief="flat",
        padx=12,
        pady=7,
        cursor="hand2",
        command=command,
    )
    if width:
        button.config(width=width)
    return button


def show_music(parent, home_callback):
    """
    Display the Music screen inside the shared InfoTechCenter window.

    parent: main content frame from Welcome.py
    home_callback: function that returns to the Welcome screen
    """
    screen = tk.Frame(parent, bg=BACKGROUND)
    screen.pack(fill="both", expand=True)

    # -------------------- HEADER -----------------------------

    header = tk.Frame(screen, bg=BACKGROUND)
    header.pack(fill="x", padx=22, pady=(12, 7))

    title_area = tk.Frame(header, bg=BACKGROUND)
    title_area.pack(side="left", fill="x", expand=True)

    tk.Label(
        title_area, text="MUSIC CENTER", font=(FONT, 22, "bold"),
        fg=PURPLE, bg=BACKGROUND
    ).pack(anchor="w")

    tk.Label(
        title_area,
        text="FREE CREATIVE COMMONS RADIO  •  MUSIC BY KEVIN MACLEOD",
        font=(FONT, 10, "bold"), fg=GRAY, bg=BACKGROUND
    ).pack(anchor="w", pady=(2, 0))

    header_buttons = tk.Frame(header, bg=BACKGROUND)
    header_buttons.pack(side="right")

    status_label = tk.Label(
        header_buttons, text="", font=(FONT, 9, "bold"),
        fg=YELLOW, bg=BACKGROUND
    )
    status_label.pack(side="left", padx=10)

    make_button(header_buttons, "⌂ HOME", home_callback).pack(side="left", padx=5)

    # If pygame is missing, explain how to install it and stop here.
    audio_error = "pygame is not installed" if not PYGAME_AVAILABLE else start_audio()
    if audio_error:
        tk.Label(
            screen,
            text=(
                "🎵\n\nThe audio system isn't ready yet.\n\n"
                "Open a terminal and run:\n    pip install pygame\n\n"
                f"Details: {audio_error}"
            ),
            font=(FONT, 15), fg=GRAY, bg=BACKGROUND, justify="center"
        ).pack(expand=True)
        return screen

    # Start the always-running watcher (only once for the whole app).
    window = parent.winfo_toplevel()
    if not player["watcher_started"]:
        player["watcher_started"] = True
        window.after(300, watcher, window)

    if player["catalog"] is None:
        request_catalog()

    # -------------------- MAIN CONTENT -----------------------

    content = tk.Frame(screen, bg=BACKGROUND)
    content.pack(fill="both", expand=True, padx=22, pady=(4, 10))
    content.grid_columnconfigure(0, weight=5, uniform="music")
    content.grid_columnconfigure(1, weight=4, uniform="music")
    content.grid_rowconfigure(0, weight=1)

    left_column = tk.Frame(content, bg=BACKGROUND)
    left_column.grid(row=0, column=0, sticky="nsew", padx=(0, 9))
    left_column.grid_columnconfigure(0, weight=1)
    left_column.grid_rowconfigure(1, weight=1)

    right_column = tk.Frame(content, bg=BACKGROUND)
    right_column.grid(row=0, column=1, sticky="nsew", padx=(9, 0))
    right_column.grid_columnconfigure(0, weight=1)
    right_column.grid_rowconfigure(1, weight=1)

    # ---------- NOW PLAYING CARD ----------
    now_card = tk.Frame(left_column, bg=PANEL, padx=18, pady=14)
    now_card.grid(row=0, column=0, sticky="ew", pady=(0, 9))
    now_card.grid_columnconfigure(1, weight=1)

    # The spinning vinyl record is drawn on a Canvas.
    RECORD = 220
    record = tk.Canvas(now_card, width=RECORD, height=RECORD,
                       bg=PANEL, highlightthickness=0)
    record.grid(row=0, column=0, rowspan=4, padx=(0, 20))

    center = RECORD / 2
    record.create_oval(4, 4, RECORD - 4, RECORD - 4, fill="#05080C", outline="#2A3B4C", width=2)
    # Grooves: circles getting smaller toward the middle
    for radius in range(100, 45, -7):
        record.create_oval(center - radius, center - radius,
                           center + radius, center + radius,
                           outline="#141C26", width=1)
    # Two light reflections that will spin around the record
    shine_parts = []
    for start in (0, 180):
        shine = record.create_arc(18, 18, RECORD - 18, RECORD - 18,
                                  start=start, extent=28, style="arc",
                                  outline="#3B4A5C", width=5)
        shine_parts.append(shine)
    # Colored center label (changes color with the station)
    record_label = record.create_oval(center - 40, center - 40,
                                      center + 40, center + 40,
                                      fill=PURPLE, outline="")
    record_icon = record.create_text(center, center - 10, text="🎵",
                                     font=(FONT, 18), fill=BACKGROUND)
    record.create_text(center, center + 18, text="ITC FM",
                       font=(FONT, 9, "bold"), fill=BACKGROUND)
    record.create_oval(center - 4, center - 4, center + 4, center + 4,
                       fill=BACKGROUND, outline="")

    tk.Label(now_card, text="NOW PLAYING", font=(FONT, 10, "bold"),
             fg=GRAY, bg=PANEL).grid(row=0, column=1, sticky="sw")

    title_label = tk.Label(now_card, text="Pick a station to start",
                           font=(FONT, 24, "bold"), fg=WHITE, bg=PANEL,
                           anchor="w", justify="left", wraplength=420)
    title_label.grid(row=1, column=1, sticky="ew")

    artist_label = tk.Label(now_card, text="Free music by Kevin MacLeod",
                            font=(FONT, 14, "bold"), fg=BLUE, bg=PANEL, anchor="w")
    artist_label.grid(row=2, column=1, sticky="ew", pady=(2, 0))

    station_label = tk.Label(now_card, text="", font=(FONT, 11, "bold"),
                             fg=PURPLE, bg=PANEL, anchor="w")
    station_label.grid(row=3, column=1, sticky="nw", pady=(6, 0))

    # ---------- PROGRESS BAR ----------
    progress_area = tk.Frame(now_card, bg=PANEL)
    progress_area.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(14, 0))
    progress_area.grid_columnconfigure(1, weight=1)

    elapsed_label = tk.Label(progress_area, text="0:00", width=5,
                             font=(FONT, 10, "bold"), fg=GRAY, bg=PANEL)
    elapsed_label.grid(row=0, column=0)

    progress = tk.Canvas(progress_area, height=16, bg=PANEL,
                         highlightthickness=0, cursor="hand2")
    progress.grid(row=0, column=1, sticky="ew", padx=6)
    progress_track = progress.create_rectangle(0, 5, 0, 11, fill="#0D1720", outline="")
    progress_fill = progress.create_rectangle(0, 5, 0, 11, fill=PURPLE, outline="")
    progress_knob = progress.create_oval(0, 1, 14, 15, fill=WHITE, outline="")

    total_label = tk.Label(progress_area, text="0:00", width=5,
                           font=(FONT, 10, "bold"), fg=GRAY, bg=PANEL)
    total_label.grid(row=0, column=2)

    def on_progress_click(event):
        """Click anywhere on the bar to jump to that part of the song."""
        song = current_song()
        width = progress.winfo_width()
        if song and song["seconds"] and width > 0:
            fraction = min(max(event.x / width, 0), 1)
            seek_to(fraction * song["seconds"])

    progress.bind("<Button-1>", on_progress_click)

    # ---------- CONTROLS ----------
    controls = tk.Frame(now_card, bg=PANEL)
    controls.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(12, 0))

    make_button(controls, "⏮", previous_song, size=18, width=3).pack(side="left", padx=(0, 8))
    play_button = make_button(controls, "▶", toggle_pause, size=18, width=3)
    play_button.config(bg=PURPLE, fg=BACKGROUND, activebackground=PINK)
    play_button.pack(side="left", padx=8)
    make_button(controls, "⏭", next_song, size=18, width=3).pack(side="left", padx=8)

    volume_area = tk.Frame(controls, bg=PANEL)
    volume_area.pack(side="right")
    tk.Label(volume_area, text="🔊", font=(FONT, 16), fg=BLUE,
             bg=PANEL).pack(side="left", padx=(0, 6))
    volume = tk.Scale(
        volume_area, from_=0, to=100, orient="horizontal", length=180,
        showvalue=False, command=set_volume, bg=BLUE, fg=WHITE,
        troughcolor="#0D1720", activebackground=WHITE,
        highlightthickness=0, bd=0, sliderrelief="flat", width=14
    )
    volume.set(int(player["volume"] * 100))
    volume.pack(side="left")

    # ---------- VISUALIZER (dancing bars) ----------
    viz_card = tk.Frame(left_column, bg=PANEL, padx=12, pady=10)
    viz_card.grid(row=1, column=0, sticky="nsew")

    visualizer = tk.Canvas(viz_card, bg="#0D1720", highlightthickness=0, height=120)
    visualizer.pack(fill="both", expand=True)

    BAR_COUNT = 36
    bar_heights = [0.05] * BAR_COUNT     # 0.0 = empty, 1.0 = full height
    bars = [visualizer.create_rectangle(0, 0, 0, 0, outline="") for _ in range(BAR_COUNT)]

    # ---------- STATIONS CARD ----------
    station_card = tk.Frame(right_column, bg=PANEL, padx=12, pady=10)
    station_card.grid(row=0, column=0, sticky="ew", pady=(0, 9))

    tk.Label(station_card, text="STATIONS", font=(FONT, 11, "bold"),
             fg=BLUE, bg=PANEL).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 6))

    station_tiles = []
    for number, (name, icon, color, feel_words) in enumerate(STATIONS):
        tile = tk.Frame(station_card, bg=PANEL_LIGHT, cursor="hand2",
                        highlightthickness=2, highlightbackground=PANEL_LIGHT)
        tile.grid(row=1 + number // 3, column=number % 3, sticky="nsew", padx=4, pady=4)
        station_card.grid_columnconfigure(number % 3, weight=1, uniform="stations")

        icon_label = tk.Label(tile, text=icon, font=(FONT, 20), fg=color, bg=PANEL_LIGHT)
        icon_label.pack(pady=(8, 0))
        name_label = tk.Label(tile, text=name, font=(FONT, 10, "bold"),
                              fg=WHITE, bg=PANEL_LIGHT)
        name_label.pack(pady=(0, 8))

        # number=number "remembers" which station this tile is for.
        for part in (tile, icon_label, name_label):
            part.bind("<Button-1>", lambda event, number=number: choose_station(number))
        station_tiles.append((tile, color))

    # ---------- UP NEXT (playlist) ----------
    list_card = tk.Frame(right_column, bg=PANEL, padx=12, pady=10)
    list_card.grid(row=1, column=0, sticky="nsew")

    tk.Label(list_card, text="UP NEXT  (click a song to play it)",
             font=(FONT, 11, "bold"), fg=BLUE, bg=PANEL).pack(anchor="w", pady=(0, 6))

    song_list = tk.Listbox(
        list_card, font=(FONT, 11), bg="#0D1720", fg=WHITE,
        selectbackground=PURPLE, selectforeground=BACKGROUND,
        highlightthickness=0, bd=0, activestyle="none"
    )
    song_list.pack(fill="both", expand=True)

    def on_song_click(event):
        selection = song_list.curselection()
        if selection:
            play_song(selection[0])

    song_list.bind("<<ListboxSelect>>", on_song_click)

    # ---------- CREDIT LINE (required by the CC BY license) ----------
    credit_bar = tk.Label(screen, text="", font=(FONT, 9, "bold"),
                          fg=GRAY, bg=BACKGROUND, anchor="w")
    credit_bar.pack(fill="x", padx=24, pady=(0, 9))

    # -------------------- ANIMATION / SCREEN UPDATE ----------------

    screen.angle = 0
    screen.shown_version = -1
    screen.shown_index = -1

    def update_screen():
        """Redraw everything about 20 times a second."""
        if not screen.winfo_exists():
            return   # We left this screen, so stop updating it.

        song = current_song()
        status = player["status"]
        playing = status == "playing"

        # Station color is used all over the screen.
        if player["station"] is not None:
            name, icon, color, _ = STATIONS[player["station"]]
        else:
            name, icon, color = "", "🎵", PURPLE

        # Song text
        if song:
            title_label.config(text=song["title"])
            artist_label.config(text="Your music" if song["path"] else ARTIST)
            station_label.config(text=f"{icon}  {name} STATION", fg=color)
        elif status == "loading" or player["pending_station"] is not None:
            title_label.config(text="Tuning in...")
        record.itemconfig(record_label, fill=color)
        record.itemconfig(record_icon, text=icon)

        # Play / pause button
        play_button.config(text="⏸" if playing else "▶", bg=color)

        # Spin the record's reflections while playing
        if playing:
            screen.angle = (screen.angle - 6) % 360
        for offset, shine in zip((0, 180), shine_parts):
            record.itemconfig(shine, start=screen.angle + offset)

        # Progress bar
        width = progress.winfo_width()
        length = song["seconds"] if song else 0
        elapsed = min(elapsed_seconds(), length) if length else elapsed_seconds()
        fraction = elapsed / length if length else 0
        x = 7 + fraction * (width - 14)
        progress.coords(progress_track, 7, 5, width - 7, 11)
        progress.coords(progress_fill, 7, 5, x, 11)
        progress.coords(progress_knob, x - 7, 1, x + 7, 15)
        progress.itemconfig(progress_fill, fill=color)
        elapsed_label.config(text=format_time(elapsed))
        total_label.config(text=format_time(length) if length else "--:--")

        # Visualizer: while playing, each bar bounces toward a random
        # height (shaped like a hill so the middle bars are taller).
        # When paused they slowly fall down.
        viz_width = visualizer.winfo_width()
        viz_height = visualizer.winfo_height()
        bar_width = viz_width / BAR_COUNT
        for number in range(BAR_COUNT):
            if playing:
                hill = 0.45 + 0.55 * math.sin(math.pi * (number + 0.5) / BAR_COUNT)
                target = random.uniform(0.15, 1.0) * hill
                bar_heights[number] += (target - bar_heights[number]) * 0.35
            else:
                bar_heights[number] = max(0.03, bar_heights[number] * 0.9)

            top = viz_height - bar_heights[number] * (viz_height - 10)
            left = number * bar_width + 2
            visualizer.coords(bars[number], left, top, left + bar_width - 4, viz_height)
            # Tall bars glow white at the top
            visualizer.itemconfig(bars[number],
                                  fill=WHITE if bar_heights[number] > 0.8 else color)

        # Highlight the selected station tile
        for number, (tile, tile_color) in enumerate(station_tiles):
            selected = number == player["station"]
            tile.config(highlightbackground=tile_color if selected else PANEL_LIGHT)

        # Refill the song list only when the playlist changed
        if screen.shown_version != player["playlist_version"]:
            screen.shown_version = player["playlist_version"]
            song_list.delete(0, "end")
            for item in player["playlist"]:
                length_text = format_time(item["seconds"]) if item["seconds"] else ""
                song_list.insert("end", f"  {item['title']}    {length_text}")
            screen.shown_index = -1

        # Highlight the current song in the list
        if player["playlist"] and screen.shown_index != player["index"]:
            screen.shown_index = player["index"]
            for row in range(song_list.size()):
                song_list.itemconfig(row, fg=WHITE)
            song_list.itemconfig(player["index"], fg=color)
            song_list.see(player["index"])

        # Status text in the header
        if player["message"]:
            status_label.config(text=player["message"].upper(), fg=YELLOW)
        else:
            status_label.config(text={"playing": "● ON AIR", "paused": "❚❚ PAUSED",
                                      "loading": "LOADING...", "stopped": "READY"}[status],
                                fg=GREEN if playing else YELLOW)

        # Credit line (the CC BY license says we must show this)
        if song and not song["path"]:
            credit_bar.config(text=(
                f'Music: "{song["title"]}" by {ARTIST} (incompetech.com)  •  '
                f"{LICENSE_TEXT}  •  creativecommons.org/licenses/by/4.0/"
            ))
        else:
            credit_bar.config(text=(
                f"All internet stations play music by {ARTIST} (incompetech.com)  •  "
                f"{LICENSE_TEXT}"
            ))

        screen.after(50, update_screen)

    update_screen()

    # Return the screen frame in case the main application wants to manage it.
    return screen


# ============================================================
# TEST THIS SCREEN BY ITSELF
# ============================================================
# Run "python Music.py" to try the music screen without Welcome.py.

if __name__ == "__main__":
    test_window = tk.Tk()
    test_window.title("Music Center Test")
    test_window.geometry("1280x720")
    test_window.configure(bg=BACKGROUND)
    show_music(test_window, test_window.destroy)
    test_window.mainloop()
