import os
import re
import json
import time
import argparse
import requests
import threading
import tkinter as tk
from evdev import categorize, ecodes
from dotenv import load_dotenv

from utils.hash import hash_value
from utils.device_grabber import find_and_grab_device
from utils.ku_leuven_api import fetch_kuleuven_profile
from utils.status_overlay import StatusBox

# Load env vars
load_dotenv()

PATTERN = re.compile(r".*([0-9a-fA-F]{14};[0-9]{10}).*")

CLIENT_ID = os.getenv("CLIENT_ID_SCANNER")
CLIENT_SECRET = os.getenv("CLIENT_SECRET_SCANNER")
TOKEN_URL = os.getenv("TOKEN_URL")
API_ENDPOINT = os.getenv("API_ENDPOINT")
PEOPLE_API_URL = os.getenv("PEOPLE_API_URL", "http://localhost:8000/api/people/")
ATTENDANCE_API_URL = os.getenv("ATTENDANCE_API_URL", "http://localhost:8000/api/attendance/")

KEY_MAP_PATH = os.getenv("KEY_MAP_PATH", "key_map.json")
with open(KEY_MAP_PATH, "r", encoding="utf-8") as f:
    KEY_MAP = json.load(f)


def get_access_token():
    try:
        response = requests.post(
            TOKEN_URL,
            data={"grant_type": "client_credentials"},
            auth=(CLIENT_ID, CLIENT_SECRET),
        )
        response.raise_for_status()
        return response.json().get("access_token")
    except Exception as e:
        print(f"[ERROR] Token fetch failed: {e}")
        return None


def get_meeting_id():
    try:
        response = requests.get("http://localhost:8000/api/meetings/current/")
        response.raise_for_status()
        return response.json().get("id")
    except Exception as e:
        print(f"[ERROR] Meeting fetch failed: {e}")
        return None


def get_person_id(first_name, last_name):
    try:
        response = requests.get(
            PEOPLE_API_URL,
            params={"firstname": first_name, "lastname": last_name},
        )
        response.raise_for_status()
        data = response.json()
        if data:
            return data[0].get("id")
        return None
    except Exception as e:
        print(f"[ERROR] Person fetch failed: {e}")
        return None


def create_person_call(first_name, last_name, r_number, r_number_hash, card_hash):
    payload = {
        "firstname": first_name,
        "lastname": last_name,
        "r_number": r_number,
        "r_number_hash": r_number_hash,
        "card_hash": card_hash,
    }
    try:
        resp = requests.post(PEOPLE_API_URL, json=payload, headers={"Content-Type": "application/json"})
        if resp.status_code == 200:
            return True
        else:
            print(f"[ERROR] API error {resp.status_code}")
            return False
    except Exception as e:
        print(f"[ERROR] Request failed: {e}")
        return False


def create_attendance_call(person_id, meeting_id):
    payload = {"person": person_id, "meeting": meeting_id}
    try:
        resp = requests.post(ATTENDANCE_API_URL, json=payload, headers={"Content-Type": "application/json"})
        if resp.status_code == 200:
            return True
        else:
            print(f"[ERROR] API error {resp.status_code}")
            return False
    except Exception as e:
        print(f"[ERROR] Request failed: {e}")
        return False


def scanner_loop(status: StatusBox, mode: int):
    """
    Background scanner loop. Thread-safe updates to StatusBox.
    """
    token = get_access_token()
    if not token:
        status.update_status("❌ Failed to get token", bg="red")
        return

    meeting_id = None
    if mode == 1:
        meeting_id = get_meeting_id()
        if not meeting_id:
            status.update_status("❌ No active meeting", bg="red")
            return
        else:
            status.update_status(f"✅ Meeting ID: {meeting_id}", bg="green")

    while True:
        scanner = find_and_grab_device(status_box=status)
        buffer = ""

        try:
            for event in scanner.read_loop():
                if event.type != ecodes.EV_KEY:
                    continue
                key_event = categorize(event)
                if key_event.keystate != key_event.key_down:
                    continue

                keycode = key_event.keycode
                if isinstance(keycode, list):
                    keycode = keycode[0]

                if keycode == "KEY_ENTER":
                    if buffer == "exit()":
                        status.update_status("👋 Exiting...", bg="black")
                        status.get_root().quit()
                        return

                    formatted = f"{buffer[:14]};{buffer[14:]}"
                    card_hash = hash_value(formatted)
                    status.update_status("Scanned, fetching data...", bg="blue")

                    match = PATTERN.search(formatted)
                    if not match:
                        status.update_status("Invalid scan", bg="orange")
                        buffer = ""
                        continue

                    serial, card_id = match.group(1).split(";")
                    profile = fetch_kuleuven_profile(token, serial, card_id, API_ENDPOINT)

                    if not profile:
                        status.update_status("❌ API error", bg="red")
                        buffer = ""
                        continue

                    first = profile.get("firstName", "").strip()
                    last = profile.get("lastName", "").strip()
                    r_number = profile.get("userName", "").strip()
                    r_number_hash = hash_value(r_number)

                    if mode == 1:
                        user_id = get_person_id(first, last)
                        if not user_id:
                            create_person_call(first, last, r_number, r_number_hash, card_hash)
                            user_id = get_person_id(first, last)
                        create_attendance_call(user_id, meeting_id)

                    if mode == 0:
                        create_person_call(first, last, r_number, r_number_hash, card_hash)

                    buffer = ""

                elif keycode in KEY_MAP:
                    buffer += KEY_MAP[keycode]

        except (OSError, IOError) as e:
            status.update_status(f"[ERROR] Device fail: {e}", bg="red")
            time.sleep(2)
            continue


def main():
    parser = argparse.ArgumentParser(description="RFID Scanner script")
    parser.add_argument("--mode", type=int, choices=[0, 1], required=True,
                        help="0 = user creation/update only, 1 = user creation + attendance")
    args = parser.parse_args()

    # Create Tk root in main thread
    root = tk.Tk()
    root.geometry("350x120+1500+900")
    root.wm_attributes("-topmost", True)
    root.overrideredirect(True)

    # Initialize StatusBox with thread-safe updates
    status = StatusBox(root)
    status.update_status("🔄 Waiting for scanner...", bg="black")

    # Start scanner loop in background thread
    threading.Thread(target=scanner_loop, args=(status, args.mode), daemon=True).start()

    # Start Tk main loop
    root.mainloop()


if __name__ == "__main__":
    main()
