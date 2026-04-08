import tkinter as tk
import time
import psutil
from screeninfo import get_monitors
from collections import deque

# Get all connected monitors
monitors = get_monitors()
windows = []

# Store FPS and CPU history for peak calculation (last 2 seconds)
fps_history = deque()
cpu_history = deque()

last_time = time.time()

# Initialize CPU measurement (required for accurate first reading)
psutil.cpu_percent(interval=None)


# Close all overlay windows when hotkey is pressed
def close_app(event=None):
    for root, _ in windows:
        root.destroy()


def update():
    global last_time

    now = time.time()

    # FPS calculation based on loop time difference
    dt = now - last_time
    fps = 1.0 / dt if dt > 0 else 0
    last_time = now

    # Store FPS values for peak calculation (last 2 seconds window)
    fps_history.append((now, fps))
    while fps_history and fps_history[0][0] < now - 2:
        fps_history.popleft()

    peak_fps = max([f for _, f in fps_history]) if fps_history else 0

    # RAM usage information
    mem = psutil.virtual_memory()
    ram_percent = mem.percent
    ram_used = mem.used / (1024 ** 3)
    ram_total = mem.total / (1024 ** 3)
    ram_free = mem.available / (1024 ** 3)

    # CPU usage information
    cpu = psutil.cpu_percent(interval=None)

    # Store CPU values for peak calculation (last 2 seconds window)
    cpu_history.append((now, cpu))
    while cpu_history and cpu_history[0][0] < now - 2:
        cpu_history.popleft()

    peak_cpu = max([c for _, c in cpu_history]) if cpu_history else 0

    # Display text shown on overlay
    text = (
        f"FPS: {fps:.1f}\n"
        f"PEAK FPS: {peak_fps:.1f}\n"
        f"RAM: {ram_percent:.1f}%\n"
        f"USED: {ram_used:.1f}/{ram_total:.1f} GB\n"
        f"FREE: {ram_free:.1f} GB\n"
        f"CPU: {cpu:.1f}%\n"
        f"CPU PEAK: {peak_cpu:.1f}%"
    )

    # Update all monitor overlays
    for _, label in windows:
        label.config(text=text)

    # Refresh loop (50ms = smooth but stable)
    windows[0][0].after(50, update)


# Create overlay window for each connected monitor
for m in monitors:
    root = tk.Tk()

    # Remove window borders and make it always on top
    root.overrideredirect(True)
    root.attributes("-topmost", True)

    # Transparent background handling
    root.attributes("-transparentcolor", "black")
    root.configure(bg="black")

    # Position window at top-left of each monitor
    offset_x = 0
    root.geometry(f"450x300+{m.x - offset_x}+{m.y}")

    # Text display settings
    label = tk.Label(
        root,
        font=("Consolas", 20, "bold"),
        fg="lime",
        bg="black",
        justify="left",
        anchor="w"
    )
    label.pack(anchor="w")

    windows.append((root, label))

    # Bind F10 key to close application
    root.bind("<F10>", close_app)


# Start update loop
windows[0][0].after(50, update)
windows[0][0].mainloop()