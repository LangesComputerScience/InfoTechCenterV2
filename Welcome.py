import tkinter as tk
from tkinter import messagebox
from datetime import datetime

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
BLUE = "#7DD3FC"
WHITE = "#FFFFFF"
GRAY = "#94A3B8"
GREEN = "#22C55E"
YELLOW = "#FACC15"


# ==========================================
# SHARED CONTENT AREA
# ==========================================

main_frame = tk.Frame(window, bg=BACKGROUND)
main_frame.pack(fill="both", expand=True)

clock_after_id = None


def clear_screen():
    """Remove the current screen and stop its clock refresh."""
    global clock_after_id

    if clock_after_id is not None:
        window.after_cancel(clock_after_id)
        clock_after_id = None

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
# SYSTEM BOOT SCREEN
# ==========================================

boot_frame = tk.Frame(main_frame, bg=BACKGROUND)
boot_frame.pack(fill="both", expand=True)

boot_title = tk.Label(
    boot_frame,
    text="INFOTECHCENTER",
    font=("Arial", 28, "bold"),
    fg=BLUE,
    bg=BACKGROUND
)
boot_title.pack(pady=(90, 10))

boot_version = tk.Label(
    boot_frame,
    text="V.2.0",
    font=("Arial", 14),
    fg=GRAY,
    bg=BACKGROUND
)
boot_version.pack(pady=5)

boot_message = tk.Label(
    boot_frame,
    text="SYSTEM BOOTING UP...",
    font=("Arial", 18, "bold"),
    fg=WHITE,
    bg=BACKGROUND
)
boot_message.pack(pady=30)

# Progress bar
progress_bar = tk.Canvas(
    boot_frame,
    width=400,
    height=12,
    bg="#344454",
    highlightthickness=0
)
progress_bar.pack()

progress_fill = progress_bar.create_rectangle(
    0, 0, 0, 12,
    fill=BLUE,
    outline=""
)

boot_percent = tk.Label(
    boot_frame,
    text="0%",
    font=("Arial", 12),
    fg=BLUE,
    bg=BACKGROUND
)
boot_percent.pack(pady=15)


# ==========================================
# BOOT ANIMATION
# ==========================================

boot_progress = 0


def boot_system():
    global boot_progress

    boot_progress += 2
    bar_width = 400 * boot_progress / 100

    progress_bar.coords(
        progress_fill,
        0, 0, bar_width, 12
    )

    boot_percent.config(text=f"{boot_progress}%")

    if boot_progress < 100:
        window.after(50, boot_system)
    else:
        boot_message.config(text="CHECKING SAFETY SYSTEMS...")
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
    window.after(4000, lambda: show_welcome_screen())


# ==========================================
# LIVE CLOCK FUNCTION
# ==========================================

def update_clock():
    global clock_after_id

    current_time = datetime.now()
    time_string = current_time.strftime("%I:%M:%S %p")
    date_string = current_time.strftime("%A, %B %d, %Y")

    clock_label.config(text=time_string)
    date_label.config(text=date_string)

    clock_after_id = window.after(1000, update_clock)


# ==========================================
# WELCOME SCREEN
# ==========================================

def show_welcome_screen():
    clear_screen()

    welcome_frame = tk.Frame(main_frame, bg=BACKGROUND)
    welcome_frame.pack(fill="both", expand=True)

    tk.Label(
        welcome_frame,
        text="INFOTECHCENTER",
        font=("Arial", 16, "bold"),
        fg=BLUE,
        bg=BACKGROUND
    ).pack(pady=(25, 5))

    tk.Label(
        welcome_frame,
        text="V.2.0",
        font=("Arial", 12),
        fg=GRAY,
        bg=BACKGROUND
    ).pack(pady=2)

    global clock_label, date_label

    clock_label = tk.Label(
        welcome_frame,
        text="",
        font=("Arial", 38, "bold"),
        fg=BLUE,
        bg=BACKGROUND
    )
    clock_label.pack(pady=15)

    date_label = tk.Label(
        welcome_frame,
        text="",
        font=("Arial", 15),
        fg=WHITE,
        bg=BACKGROUND
    )
    date_label.pack(pady=5)

    tk.Label(
        welcome_frame,
        text="WELCOME ABOARD!",
        font=("Arial", 36, "bold"),
        fg=WHITE,
        bg=BACKGROUND
    ).pack(pady=35)

    tk.Label(
        welcome_frame,
        text="We're glad you're here. Enjoy the journey!",
        font=("Arial", 17),
        fg=BLUE,
        bg=BACKGROUND
    ).pack(pady=5)

    # Application buttons open their screens inside this same window.
    button_row = tk.Frame(welcome_frame, bg=BACKGROUND)
    button_row.pack(side="bottom", pady=25)

    fuel_button = tk.Button(
        button_row,
        text="⛽  FUEL",
        font=("Arial", 15, "bold"),
        fg=WHITE,
        bg="#344454",
        activebackground="#455A70",
        activeforeground=WHITE,
        width=16,
        height=2,
        relief="flat",
        cursor="hand2",
        command=open_fuel
    )
    fuel_button.pack(side="left", padx=10)

    weather_button = tk.Button(
        button_row,
        text="🌦  WEATHER",
        font=("Arial", 15, "bold"),
        fg=WHITE,
        bg="#344454",
        activebackground="#455A70",
        activeforeground=WHITE,
        width=16,
        height=2,
        relief="flat",
        cursor="hand2",
        command=open_weather
    )
    weather_button.pack(side="left", padx=10)

    update_clock()


# ==========================================
# START APPLICATION
# ==========================================

window.after(500, boot_system)
window.mainloop()
