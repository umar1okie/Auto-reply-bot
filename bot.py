import pyautogui
import time
import pyperclip
import pygetwindow as gw
import keyboard
import threading
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ============================================================
# OFFSET CONFIGURATION (pixels from the WhatsApp window's top-left corner)
# If the selection is off, run:  python bot.py --calibrate
# to find the correct offsets for your screen.
# ============================================================
SELECT_START_OFFSET = (966, 300)      # Top-left of chat area
SELECT_END_OFFSET   = (2482, 1216)    # Bottom-right of chat area
DESELECT_OFFSET     = (1994, 281)     # Neutral spot to click after copying
MESSAGE_BOX_OFFSET  = (1610, 1311)    # Message input box
# ============================================================

# Global flag for quitting
running = True


def quit_bot():
    global running
    running = False
    print("\n[BOT] Ctrl+Q pressed — stopping after current cycle...")


def is_last_message_from_sender(chat_log, sender_name="Arsal"):
    messages = chat_log.strip().split("/2026] ")[-1]
    if sender_name in messages:
        return True
    return False


def get_whatsapp_window():
    """Find the WhatsApp window dynamically."""
    windows = gw.getWindowsWithTitle("WhatsApp")
    if not windows:
        print("[BOT] WhatsApp window not found! Make sure WhatsApp is open.")
        return None
    return windows[0]


def get_coords(win):
    """Calculate screen coordinates from window position + offsets."""
    wx, wy = win.left, win.top
    return {
        "select_start": (wx + SELECT_START_OFFSET[0], wy + SELECT_START_OFFSET[1]),
        "select_end":   (wx + SELECT_END_OFFSET[0],   wy + SELECT_END_OFFSET[1]),
        "deselect":     (wx + DESELECT_OFFSET[0],      wy + DESELECT_OFFSET[1]),
        "message_box":  (wx + MESSAGE_BOX_OFFSET[0],   wy + MESSAGE_BOX_OFFSET[1]),
    }


def run_calibration():
    """Help user find the right offsets by printing window info and mouse position."""
    win = get_whatsapp_window()
    if win is None:
        return

    print(f"\n WhatsApp window found:")
    print(f"   Position : left={win.left}, top={win.top}")
    print(f"   Size     : {win.width} x {win.height}")
    print(f"\n Move your mouse to each position and note the coordinates.")
    print(f" The OFFSET = mouse_position - window_position")
    print(f"   window top-left = ({win.left}, {win.top})")
    print(f"\n Press Ctrl+C to stop.\n")

    try:
        while True:
            mx, my = pyautogui.position()
            offset_x = mx - win.left
            offset_y = my - win.top
            print(f"   Mouse: ({mx}, {my})  =>  Offset: ({offset_x}, {offset_y})    ", end="\r")
            time.sleep(0.2)
    except KeyboardInterrupt:
        print("\n\n Calibration done. Update the OFFSET values at the top of bot.py")


# ---- Check for calibration mode ----
import sys
if "--calibrate" in sys.argv:
    run_calibration()
    sys.exit()

# ---- Register Ctrl+Q to quit ----
keyboard.add_hotkey("ctrl+q", quit_bot)

# ---- Find and focus WhatsApp ----
win = get_whatsapp_window()
if win is None:
    sys.exit()

print(f"[BOT] WhatsApp window found at ({win.left}, {win.top}), size {win.width}x{win.height}")
print(f"[BOT] Press Ctrl+Q anytime to quit.")
print(f"[BOT] Starting in 3 seconds...")
time.sleep(3)

win.activate()
time.sleep(1)

while running:
    # Re-fetch window position each loop in case it moved
    win = get_whatsapp_window()
    if win is None:
        print("[BOT] WhatsApp window lost! Exiting.")
        break

    coords = get_coords(win)

    # Select chat text by dragging
    pyautogui.moveTo(*coords["select_start"])
    time.sleep(1)

    pyautogui.mouseDown()
    time.sleep(1)
    pyautogui.moveTo(*coords["select_end"], duration=1.0)
    time.sleep(0.2)
    pyautogui.mouseUp()
    time.sleep(1)

    # Copy selected text
    pyautogui.hotkey("ctrl", "c")
    time.sleep(1)
    pyautogui.click(*coords["deselect"])

    # Get copied text
    chat_history = pyperclip.paste()
    print(chat_history)

    if not running:
        break

    if is_last_message_from_sender(chat_history):

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a person named Umar who speaks Urdu as well as english. You are from pakistan. You analyze chat history and respond like Umar. Output should be next chat response (text message only)"},
                {"role": "user", "content": chat_history}
            ]
        )

        response = response.choices[0].message.content
        pyperclip.copy(response)

        pyautogui.click(*coords["message_box"])
        time.sleep(1)

        pyautogui.hotkey("ctrl", "v")
        time.sleep(1)

        pyautogui.press("enter")

print("[BOT] Stopped.")
