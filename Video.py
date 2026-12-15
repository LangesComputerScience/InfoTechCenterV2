"""
INFOTECHCENTER V2 - VIDEO CENTER

This screen is designed to open inside Welcome.py's existing Tkinter window.
It plays a playlist of short, professionally filmed car videos.

Every video is free and legal to use because it comes from Pexels.com.
The Pexels License says the videos are free to use and credit is not
required, but it's good manners (and good practice!) to credit the
filmmaker, so the screen always shows who made the video.
License details: https://www.pexels.com/license/

How it works:
  1. When a video is picked, its MP4 file is downloaded into a
     "video_cache" folder next to this file (only the first time).
  2. OpenCV (the "cv2" package) opens the MP4 and reads it one frame
     (one picture) at a time.
  3. Pillow turns each frame into a picture Tkinter can show, and we
     swap the picture about 30 times a second. That's all a video is:
     lots of pictures shown very quickly!
  4. Put your own .mp4 files in a "MyVideos" folder next to this file
     and they show up at the end of the playlist.

These videos have no sound. Tip: start a station on the MUSIC screen
first. The music keeps playing while you watch!

Install the two video packages once (or just run install_video.py):
    py -m pip install opencv-python pillow
"""

import tkinter as tk
from urllib.request import Request, urlopen
import os
import queue
import threading
import time

# OpenCV reads the video and Pillow converts the frames for Tkinter.
# The screen still opens (with instructions) if they aren't installed yet.
try:
    import cv2
    from PIL import Image, ImageTk
    VIDEO_PACKAGES_READY = True
except ImportError:
    VIDEO_PACKAGES_READY = False


# ============================================================
# DESIGN (same dark palette as Music.py and Welcome.py)
# ============================================================

BACKGROUND = "#101923"
PANEL = "#192735"
PANEL_LIGHT = "#223545"
SCREEN_BLACK = "#05080C"
BLUE = "#7DD3FC"
WHITE = "#FFFFFF"
GRAY = "#A7B5C2"
GREEN = "#4ADE80"
YELLOW = "#FBBF24"
RED = "#FB7185"
ORANGE = "#FB923C"

ACCENT = ORANGE    # The Video Center's main color. Try BLUE or GREEN!
FONT = "Arial"


# ============================================================
# VIDEO PLAYLIST
# ============================================================
# Each video is a dictionary. "urls" is a list of download links: the
# program tries them in order, so if one stops working it uses the next.
# The first link is usually the smaller 720p file (faster to download).
#
# Want to add a video? Find a car video on pexels.com, click the arrow
# next to "Free download", right-click a size and copy its link, then
# add one more dictionary below. Pick videos that are school appropriate!

PEXELS_FILES = "https://videos.pexels.com/video-files/"

VIDEOS = [
    {
        "title": "Drifting on the Race Track",
        "creator": "WeStarMoney Rec",
        "length": "0:29",
        "page": "https://www.pexels.com/video/cars-competing-on-a-racing-track-10825298/",
        "urls": [
            PEXELS_FILES + "10825298/10825298-hd_1280_720_24fps.mp4",
            PEXELS_FILES + "10825298/10825298-hd_1920_1080_24fps.mp4",
        ],
    },
    {
        "title": "Red Sports Car on a Scenic Road",
        "creator": "Harvey Tan Villarino",
        "length": "0:11",
        "page": "https://www.pexels.com/video/sleek-red-sports-car-driving-on-scenic-road-36224046/",
        "urls": [
            PEXELS_FILES + "36224046/15362159_1920_1080_120fps.mp4",
        ],
    },
    {
        "title": "Drone View of a Winding Road",
        "creator": "Jozef Papp",
        "length": "0:06",
        "page": "https://www.pexels.com/video/aerial-view-of-sports-cars-on-winding-road-5705916/",
        "urls": [
            PEXELS_FILES + "5705916/5705916-hd_1280_720_30fps.mp4",
            PEXELS_FILES + "5705916/5705916-uhd_2560_1440_30fps.mp4",
        ],
    },
    {
        "title": "Sports Car on a Mountain Road",
        "creator": "Harvey Tan Villarino",
        "length": "0:09",
        "page": "https://www.pexels.com/video/sports-car-driving-on-curvy-mountain-road-36223788/",
        "urls": [
            PEXELS_FILES + "36223788/15362021_1920_1080_120fps.mp4",
        ],
    },
    {
        "title": "Orange Supercar on an Open Road",
        "creator": "Mustafa Akkuş",
        "length": "0:04",
        "page": "https://www.pexels.com/video/orange-car-on-road-14052063/",
        "urls": [
            PEXELS_FILES + "14052063/14052063-hd_1280_720_25fps.mp4",
            PEXELS_FILES + "14052063/14052063-hd_1920_1080_25fps.mp4",
        ],
    },
    {
        "title": "Highway Drive at Sunset",
        "creator": "Allan González",
        "length": "0:29",
        "page": "https://www.pexels.com/video/scenic-highway-drive-at-sunset-40612791/",
        "urls": [
            PEXELS_FILES + "40612791/17351245_2560_1440_30fps.mp4",
        ],
    },
]

LICENSE_TEXT = "Free to use under the Pexels License (pexels.com/license)"

# Pexels' servers like to know who is downloading, so we send a name.
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) InfoTechCenterV2/2.0 (student project)"

# Folders live next to this Video.py file.
APP_FOLDER = os.path.dirname(os.path.abspath(__file__))
CACHE_FOLDER = os.path.join(APP_FOLDER, "video_cache")
MY_VIDEOS_FOLDER = os.path.join(APP_FOLDER, "MyVideos")

MAX_SCREEN_FPS = 30    # We never redraw more than 30 times a second


# ============================================================
# SMALL HELPER FUNCTIONS
# ============================================================

def format_time(seconds):
    """Turn 75 seconds into '1:15' for the screen."""
    seconds = max(0, int(seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"


def find_my_videos():
    """List the videos students put into the MyVideos folder."""
    os.makedirs(MY_VIDEOS_FOLDER, exist_ok=True)
    videos = []
    for filename in sorted(os.listdir(MY_VIDEOS_FOLDER)):
        if filename.lower().endswith((".mp4", ".mov", ".avi", ".mkv", ".webm")):
            videos.append({
                "title": os.path.splitext(filename)[0],
                "creator": "You!",
                "length": "",
                "page": "",
                "urls": [],
                "path": os.path.join(MY_VIDEOS_FOLDER, filename),
            })
    return videos


def cache_name(video):
    """The file name a video gets inside the video_cache folder."""
    # The last part of the first link is already a unique file name.
    return video["urls"][0].split("/")[-1]


# ============================================================
# DOWNLOADING (runs in a background thread so the screen
# never freezes while a big file comes in)
# ============================================================

def download_video(video, report_progress):
    """
    Return a file on this computer for the video, downloading it if needed.
    report_progress(percent) is called while the download is running.
    """
    if video.get("path"):
        return video["path"]          # A MyVideos file is already here

    os.makedirs(CACHE_FOLDER, exist_ok=True)
    saved_file = os.path.join(CACHE_FOLDER, cache_name(video))
    if os.path.exists(saved_file) and os.path.getsize(saved_file) > 0:
        return saved_file             # Downloaded last time!

    last_error = None
    for url in video["urls"]:
        try:
            request = Request(url, headers={"User-Agent": USER_AGENT})
            with urlopen(request, timeout=30) as response:
                total = int(response.headers.get("Content-Length") or 0)

                # Write to a temporary name first, then rename, so a
                # half-finished download never looks like a whole video.
                temp_file = f"{saved_file}.{threading.get_ident()}.part"
                received = 0
                with open(temp_file, "wb") as file:
                    while True:
                        chunk = response.read(256 * 1024)   # 256 KB at a time
                        if not chunk:
                            break
                        file.write(chunk)
                        received += len(chunk)
                        if total:
                            report_progress(int(received * 100 / total))

            os.replace(temp_file, saved_file)
            return saved_file
        except Exception as error:
            last_error = error        # Try the next link in the list

    raise RuntimeError(f"Every download link failed ({last_error})")


# ============================================================
# BUTTON HELPER
# ============================================================

def make_button(parent, text, command, size=10, width=None):
    """A flat dark button that matches the HOME button on other screens."""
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


# ============================================================
# VIDEO SCREEN
# ============================================================

def show_video(parent, home_callback):
    """
    Display the Video screen inside the shared InfoTechCenter window.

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
        title_area, text="VIDEO CENTER", font=(FONT, 22, "bold"),
        fg=ACCENT, bg=BACKGROUND
    ).pack(anchor="w")

    tk.Label(
        title_area,
        text="FREE CAR VIDEOS FROM PEXELS  •  FOR PASSENGERS OR WHEN PARKED",
        font=(FONT, 10, "bold"), fg=GRAY, bg=BACKGROUND
    ).pack(anchor="w", pady=(2, 0))

    make_button(header, "⌂ HOME", home_callback).pack(side="right", padx=5)

    # If OpenCV or Pillow is missing, explain how to install them and stop.
    if not VIDEO_PACKAGES_READY:
        tk.Label(
            screen,
            text=(
                "🎬\n\nThe video system isn't ready yet.\n\n"
                "Run install_video.py once (the same way you run Welcome.py),\n"
                "or open a terminal and type:\n\n"
                "    py -m pip install opencv-python pillow\n\n"
                "Then restart InfoTechCenter."
            ),
            font=(FONT, 15), fg=GRAY, bg=BACKGROUND, justify="center"
        ).pack(expand=True)
        return screen

    # -------------------- PLAYER STATE -----------------------
    # Everything the player needs to remember lives in this dictionary.

    playlist = VIDEOS + find_my_videos()

    player = {
        "index": 0,             # Which video in the playlist
        "capture": None,        # OpenCV's video reader for the open file
        "fps": 30.0,            # Frames per second of the open video
        "frame_count": 0,       # How many frames the open video has
        "frame_number": 0,      # Which frame is on screen right now
        "status": "stopped",    # stopped, loading, playing or paused
        "start_time": 0.0,      # Clock time when frame 0 "would have" played
        "repeat_one": False,    # True = repeat the same video forever
        "load_id": 0,           # Lets us ignore old, slow downloads
        "message": "",          # Text shown on the black screen
        "picture": None,        # Keeps the current frame alive for Tkinter
    }

    # Background threads must not touch Tkinter directly. They drop
    # messages into this queue and update_screen() picks them up.
    messages = queue.Queue()

    # -------------------- MAIN CONTENT -----------------------

    content = tk.Frame(screen, bg=BACKGROUND)
    content.pack(fill="both", expand=True, padx=22, pady=(4, 6))
    content.grid_columnconfigure(0, weight=7)
    content.grid_columnconfigure(1, weight=3, minsize=300)
    content.grid_rowconfigure(0, weight=1)

    # ---------- VIDEO CARD (left) ----------
    video_card = tk.Frame(content, bg=PANEL, padx=14, pady=12)
    video_card.grid(row=0, column=0, sticky="nsew", padx=(0, 9))
    video_card.grid_columnconfigure(0, weight=1)
    video_card.grid_rowconfigure(0, weight=1)

    # The video is drawn on a Canvas. A Canvas keeps its size when we put
    # a picture on it, so the layout doesn't jump around.
    video_canvas = tk.Canvas(video_card, bg=SCREEN_BLACK, highlightthickness=0,
                             width=640, height=360, cursor="hand2")
    video_canvas.grid(row=0, column=0, sticky="nsew")
    frame_image = video_canvas.create_image(0, 0, anchor="center")
    overlay_text = video_canvas.create_text(
        0, 0, text="", fill=WHITE, font=(FONT, 18, "bold"), justify="center"
    )

    # ---------- PROGRESS BAR ----------
    progress_area = tk.Frame(video_card, bg=PANEL)
    progress_area.grid(row=1, column=0, sticky="ew", pady=(12, 0))
    progress_area.grid_columnconfigure(1, weight=1)

    elapsed_label = tk.Label(progress_area, text="0:00", width=5,
                             font=(FONT, 10, "bold"), fg=GRAY, bg=PANEL)
    elapsed_label.grid(row=0, column=0)

    progress = tk.Canvas(progress_area, height=16, bg=PANEL,
                         highlightthickness=0, cursor="hand2")
    progress.grid(row=0, column=1, sticky="ew", padx=6)
    progress_track = progress.create_rectangle(0, 5, 0, 11, fill="#0D1720", outline="")
    progress_fill = progress.create_rectangle(0, 5, 0, 11, fill=ACCENT, outline="")
    progress_knob = progress.create_oval(0, 1, 14, 15, fill=WHITE, outline="")

    total_label = tk.Label(progress_area, text="0:00", width=5,
                           font=(FONT, 10, "bold"), fg=GRAY, bg=PANEL)
    total_label.grid(row=0, column=2)

    # ---------- CONTROLS ----------
    controls = tk.Frame(video_card, bg=PANEL)
    controls.grid(row=2, column=0, sticky="ew", pady=(10, 0))

    # The buttons call functions defined further down. "lambda:" waits
    # until the click to look the function up, so the order doesn't matter.
    make_button(controls, "⏮", lambda: previous_video(), size=18, width=3).pack(side="left", padx=(0, 8))
    play_button = make_button(controls, "▶", lambda: toggle_pause(), size=18, width=3)
    play_button.config(bg=ACCENT, fg=BACKGROUND, activebackground=YELLOW)
    play_button.pack(side="left", padx=8)
    make_button(controls, "⏭", lambda: next_video(), size=18, width=3).pack(side="left", padx=8)

    repeat_button = make_button(controls, "🔁 REPEAT: ALL", lambda: toggle_repeat(), size=11)
    repeat_button.pack(side="right")

    # ---------- RIGHT COLUMN ----------
    right_column = tk.Frame(content, bg=BACKGROUND)
    right_column.grid(row=0, column=1, sticky="nsew", padx=(9, 0))
    right_column.grid_columnconfigure(0, weight=1)
    right_column.grid_rowconfigure(1, weight=1)

    # Now Playing card
    info_card = tk.Frame(right_column, bg=PANEL, padx=14, pady=12)
    info_card.grid(row=0, column=0, sticky="ew", pady=(0, 9))

    tk.Label(info_card, text="NOW SHOWING", font=(FONT, 10, "bold"),
             fg=GRAY, bg=PANEL).pack(anchor="w")
    title_label = tk.Label(info_card, text="", font=(FONT, 17, "bold"),
                           fg=WHITE, bg=PANEL, anchor="w", justify="left",
                           wraplength=330)
    title_label.pack(anchor="w", fill="x")
    creator_label = tk.Label(info_card, text="", font=(FONT, 12, "bold"),
                             fg=BLUE, bg=PANEL, anchor="w")
    creator_label.pack(anchor="w", pady=(4, 0))
    tk.Label(info_card, text="🔇 No sound. Start the MUSIC screen\nfirst for a soundtrack!",
             font=(FONT, 10), fg=GRAY, bg=PANEL, justify="left").pack(anchor="w", pady=(8, 0))

    # Playlist card
    list_card = tk.Frame(right_column, bg=PANEL, padx=12, pady=10)
    list_card.grid(row=1, column=0, sticky="nsew")

    tk.Label(list_card, text="PLAYLIST  (click a video to play it)",
             font=(FONT, 11, "bold"), fg=BLUE, bg=PANEL).pack(anchor="w", pady=(0, 6))

    video_list = tk.Listbox(
        list_card, font=(FONT, 11), bg="#0D1720", fg=WHITE,
        selectbackground=ACCENT, selectforeground=BACKGROUND,
        highlightthickness=0, bd=0, activestyle="none", exportselection=False
    )
    video_list.pack(fill="both", expand=True)

    for video in playlist:
        length = f"  ({video['length']})" if video["length"] else ""
        video_list.insert("end", f"  🚗  {video['title']}{length}")

    tk.Label(list_card, text="Add your own .mp4 files to the MyVideos folder",
             font=(FONT, 9), fg=GRAY, bg=PANEL).pack(anchor="w", pady=(6, 0))

    # ---------- CREDIT LINE ----------
    credit_bar = tk.Label(screen, text="", font=(FONT, 9, "bold"),
                          fg=GRAY, bg=BACKGROUND, anchor="w")
    credit_bar.pack(fill="x", padx=24, pady=(0, 9))

    # ==========================================================
    # PLAYER FUNCTIONS
    # ==========================================================

    def close_video_file():
        if player["capture"] is not None:
            player["capture"].release()
            player["capture"] = None

    def load_video(index):
        """Get the video file ready in the background, then play it."""
        close_video_file()
        player["index"] = index % len(playlist)
        player["load_id"] += 1
        my_load_id = player["load_id"]
        video = playlist[player["index"]]

        player["status"] = "loading"
        player["message"] = "Loading video..."
        video_canvas.itemconfig(frame_image, image="")

        # Highlight the video in the playlist.
        video_list.selection_clear(0, "end")
        video_list.selection_set(player["index"])
        video_list.see(player["index"])

        def report_progress(percent):
            messages.put(("progress", my_load_id, percent))

        def worker():
            try:
                path = download_video(video, report_progress)
                messages.put(("ready", my_load_id, path))
            except Exception as error:
                messages.put(("error", my_load_id, str(error)))

        threading.Thread(target=worker, daemon=True).start()

    def start_playback(path):
        """Called on the main thread once the MP4 is on this computer."""
        capture = cv2.VideoCapture(path)
        if not capture.isOpened():
            player["status"] = "stopped"
            player["message"] = "This video file couldn't be opened.\nPress ⏭ for the next one."
            return

        player["capture"] = capture
        player["fps"] = capture.get(cv2.CAP_PROP_FPS) or 30.0
        player["frame_count"] = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        player["frame_number"] = -1
        player["status"] = "playing"
        player["message"] = ""
        player["start_time"] = time.perf_counter()

        # Download the next video early so it starts instantly.
        next_one = playlist[(player["index"] + 1) % len(playlist)]

        def prefetch():
            try:
                download_video(next_one, lambda percent: None)
            except Exception:
                pass   # Not a problem: it will try again when it's needed.

        threading.Thread(target=prefetch, daemon=True).start()

    def current_seconds():
        return max(0, player["frame_number"]) / player["fps"]

    def total_seconds():
        return player["frame_count"] / player["fps"] if player["fps"] else 0

    def toggle_pause():
        if player["status"] == "playing":
            player["status"] = "paused"
        elif player["status"] == "paused":
            # Pretend we started earlier so the video continues from here.
            player["status"] = "playing"
            player["start_time"] = time.perf_counter() - current_seconds()
        elif player["status"] == "stopped":
            load_video(player["index"])

    def next_video():
        load_video(player["index"] + 1)

    def previous_video():
        # Like a real player: after 3 seconds, "back" restarts the video.
        if player["capture"] is not None and current_seconds() > 3:
            seek_to(0)
        else:
            load_video(player["index"] - 1)

    def toggle_repeat():
        player["repeat_one"] = not player["repeat_one"]
        repeat_button.config(
            text="🔂 REPEAT: ONE" if player["repeat_one"] else "🔁 REPEAT: ALL"
        )

    def seek_to(seconds):
        """Jump to a spot in the video."""
        capture = player["capture"]
        if capture is None:
            return
        frame = int(seconds * player["fps"])
        frame = min(max(frame, 0), max(player["frame_count"] - 1, 0))
        capture.set(cv2.CAP_PROP_POS_FRAMES, frame)
        player["frame_number"] = frame - 1
        player["start_time"] = time.perf_counter() - seconds
        if player["status"] == "paused":
            show_next_frame()     # Show the new spot even while paused

    def on_progress_click(event):
        """Click anywhere on the bar to jump to that part of the video."""
        width = progress.winfo_width()
        if player["capture"] is not None and width > 0:
            fraction = min(max(event.x / width, 0), 1)
            seek_to(fraction * total_seconds())

    def on_video_click(event):
        toggle_pause()     # Tap the video to pause / play, like a phone

    def on_list_click(event):
        selection = video_list.curselection()
        if selection and selection[0] != player["index"]:
            load_video(selection[0])

    progress.bind("<Button-1>", on_progress_click)
    video_canvas.bind("<Button-1>", on_video_click)
    video_list.bind("<<ListboxSelect>>", on_list_click)

    def show_next_frame():
        """Read one frame from the video and draw it on the canvas."""
        ok, frame = player["capture"].read()
        if not ok:
            return False
        player["frame_number"] += 1

        # Fit the frame inside the canvas without stretching it.
        canvas_w = max(video_canvas.winfo_width(), 1)
        canvas_h = max(video_canvas.winfo_height(), 1)
        frame_h, frame_w = frame.shape[:2]
        scale = min(canvas_w / frame_w, canvas_h / frame_h)
        new_size = (max(int(frame_w * scale), 1), max(int(frame_h * scale), 1))
        frame = cv2.resize(frame, new_size, interpolation=cv2.INTER_LINEAR)

        # OpenCV stores colors as Blue-Green-Red. Pillow wants Red-Green-Blue.
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        picture = ImageTk.PhotoImage(Image.fromarray(frame))

        video_canvas.itemconfig(frame_image, image=picture)
        # Tkinter forgets pictures that Python isn't holding on to,
        # so we keep a reference in the player dictionary.
        player["picture"] = picture
        return True

    def play_frames():
        """Catch the video up to where it should be by now."""
        # Which frame should be on screen right now?
        elapsed = time.perf_counter() - player["start_time"]
        target_frame = int(elapsed * player["fps"])

        # Skip frames we're behind on (grab() is faster than read()).
        skipped = 0
        while player["frame_number"] < target_frame - 1 and skipped < 8:
            if not player["capture"].grab():
                break
            player["frame_number"] += 1
            skipped += 1

        # A slow computer can't catch up: just play a little slower.
        if skipped == 8:
            player["start_time"] = time.perf_counter() - current_seconds()

        if player["frame_number"] < target_frame:
            if not show_next_frame():
                video_finished()

    def video_finished():
        if player["repeat_one"]:
            seek_to(0)
        else:
            next_video()

    # ==========================================================
    # SCREEN UPDATE LOOP
    # ==========================================================

    def update_screen():
        """Runs over and over while this screen is open."""
        if not screen.winfo_exists():
            close_video_file()   # We left the screen: stop the video.
            return

        # Messages from the download thread
        while not messages.empty():
            message = messages.get()
            if message[1] != player["load_id"]:
                continue   # An old download we don't care about anymore
            if message[0] == "progress":
                player["message"] = f"Downloading video...  {message[2]}%"
            elif message[0] == "ready":
                start_playback(message[2])
            elif message[0] == "error":
                player["status"] = "stopped"
                player["message"] = ("Video download failed.\n"
                                     "Check the internet, then press ▶\n"
                                     "or press ⏭ to try the next video.")

        if player["status"] == "playing" and player["capture"] is not None:
            play_frames()

        # Keep the picture and text centered in the canvas.
        canvas_w = video_canvas.winfo_width()
        canvas_h = video_canvas.winfo_height()
        video_canvas.coords(frame_image, canvas_w / 2, canvas_h / 2)
        video_canvas.coords(overlay_text, canvas_w / 2, canvas_h / 2)
        overlay = player["message"]
        if player["status"] == "paused":
            overlay = "⏸  PAUSED"
        video_canvas.itemconfig(overlay_text, text=overlay)
        video_canvas.tag_raise(overlay_text)

        # Text about the video
        video = playlist[player["index"]]
        title_label.config(text=video["title"])
        if video.get("path"):
            creator_label.config(text="Your video")
            credit_bar.config(text=f"Playing from your MyVideos folder: {video['title']}")
        else:
            creator_label.config(text=f"🎥 Video by {video['creator']}")
            credit_bar.config(
                text=f"“{video['title']}” video by {video['creator']} on Pexels  •  {LICENSE_TEXT}"
            )

        # Play / pause button
        play_button.config(text="⏸" if player["status"] == "playing" else "▶")

        # Progress bar
        width = progress.winfo_width()
        total = total_seconds() if player["capture"] is not None else 0
        now = current_seconds() if player["capture"] is not None else 0
        fraction = min(now / total, 1) if total else 0
        x = 7 + fraction * (width - 14)
        progress.coords(progress_track, 7, 5, width - 7, 11)
        progress.coords(progress_fill, 7, 5, x, 11)
        progress.coords(progress_knob, x - 7, 1, x + 7, 15)
        elapsed_label.config(text=format_time(now))
        total_label.config(text=format_time(total))

        # Come back soon. Faster videos need a faster loop (max 30 times/sec).
        delay = int(1000 / min(player["fps"], MAX_SCREEN_FPS))
        screen.after(max(delay // 2, 10), update_screen)

    # Start with the first video in the playlist.
    load_video(0)
    update_screen()
    return screen


# ============================================================
# TEST THIS SCREEN ON ITS OWN
# ============================================================
# Run Video.py by itself to try the screen without the whole app.

if __name__ == "__main__":
    test_window = tk.Tk()
    test_window.title("Video Center Test")
    test_window.geometry("1280x760")
    test_window.configure(bg=BACKGROUND)
    show_video(test_window, test_window.destroy)
    test_window.mainloop()
