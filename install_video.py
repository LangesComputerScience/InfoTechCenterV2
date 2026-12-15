"""
Run this file ONCE (just like you run Welcome.py) to install the two
packages the Video page needs:
    opencv-python  - opens MP4 files and reads them one frame at a time
    pillow         - turns each frame into a picture Tkinter can show
It installs them into the same Python that runs this file, so no
typing in the terminal is needed.
"""
import subprocess
import sys

print("Installing opencv-python and pillow... this can take a minute.")
subprocess.run([sys.executable, "-m", "pip", "install", "opencv-python", "pillow"])

try:
    import cv2
    from PIL import Image, ImageTk
    print("\nSUCCESS! OpenCV", cv2.__version__, "and Pillow are installed.")
    print("You can now run Welcome.py and open the Video page.")
except ImportError:
    print("\nSomething did not install. Copy the red text above and send it to Claude.")
