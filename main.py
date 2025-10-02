import os
import re
import json
import time
import requests
import sqlite3
import threading
import tkinter as tk
from evdev import categorize, ecodes
from dotenv import load_dotenv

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
    
def createDB(location: str='scan.db'):
    connector = sqlite3.connect(location)

    print('Database was opened successfully')

    connector.execute('''CREATE TABLE IF NOT EXISTS PEOPLE
            (ID INTEGER PRIMARY KEY AUTOINCREMENT,
            FIRSTNAME TEXT NOT NULL,
            LASTNAME TEXT NOT NULL,
            RNUMBER CHAR(50),
            CARDNUMBER TEXT);''')

    print("Table created successfully")

    connector.close()



def create_attendance_call(firstName: str, lastName: str, kuleuvenId: str, cardId: str, meetingId: int, meetingUrl: str):
    payload = {
        "firstName": firstName,
        "lastName": lastName,
        "kuleuvenId": kuleuvenId,
        "cardId": cardId,
        "meetingId": meetingId
    }
    try:
        resp = requests.post(meetingUrl, json=payload, headers={"Content-Type": "application/json"})
        if resp.status_code == 200:
            return True
        else:
            print(f"[ERROR] API error {resp.status_code}")
            return False
    except Exception as e:
        print(f"[ERROR] Request failed: {e}")
        return False


def scanner_loop(status: StatusBox, meetingId: int, meetingUrl: str, path:str):
    """
    Background scanner loop. Thread-safe updates to StatusBox.
    """
    token = get_access_token()
    if not token:
        status.update_status("❌ Failed to get token", bg="red")
        return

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

                    cardId = f"{buffer[:14]};{buffer[14:]}"
                    status.update_status("Scanned, fetching data...", bg="blue")

                    match = PATTERN.search(cardId)
                    if not match:
                        status.update_status("Invalid scan", bg="orange")
                        buffer = ""
                        continue

                    connector = sqlite3.connect(path)
                    cursor = connector.cursor()
                    cursor.execute("SELECT firstname, lastname, rnumber FROM PEOPLE WHERE cardnumber = ?", (cardId,) )
                    person = cursor.fetchone()
                    print(person)
                    if person is None or person == []:
                        serial, usercardId = match.group(1).split(";")
                        profile = fetch_kuleuven_profile(token, serial, usercardId, API_ENDPOINT)

                        if not profile:
                            status.update_status("❌ API error", bg="red")
                            buffer = ""
                            continue

                        firstName = profile.get("firstName", "").strip()
                        lastName = profile.get("lastName", "").strip()
                        kuleuvenId = profile.get("userName", "").strip()
                        print(firstName, lastName, kuleuvenId, cardId)
                        cursor.execute('INSERT INTO PEOPLE (FIRSTNAME, LASTNAME, RNUMBER, CARDNUMBER) values(?, ?, ?, ?);', (firstName, lastName, kuleuvenId, cardId,))
                        connector.commit()
                    else:
                        print(person)
                        firstName = person[0]
                        lastName = person[1]
                        kuleuvenId = person[2]
                    
                    connector.close()

                    attendanceStatus: bool = create_attendance_call(firstName=firstName, lastName=lastName, kuleuvenId=kuleuvenId ,cardId=cardId, meetingId=meetingId, meetingUrl=meetingUrl)
                    if attendanceStatus:
                        status.update_status("Attendance succesfully created", bg="green")
                    else:
                        status.update_status("The creation of the attendance failed", bg="red")
                    buffer = ""

                elif keycode in KEY_MAP:
                    buffer += KEY_MAP[keycode]

        except (OSError, IOError) as e:
            status.update_status(f"[ERROR] Device fail: {e}", bg="red")
            time.sleep(2)
            continue


def main():
    createDB()
    meetingId = int(input("Give the meeting id: "))
    meetingUrl = f'http://localhost:5173/{meetingId}'
    path = 'scan.db'
    # Create Tk root in main thread
    root = tk.Tk()
    root.geometry("350x120+1500+900")
    root.wm_attributes("-topmost", True)

    root.overrideredirect(True)

    # Initialize StatusBox with thread-safe updates
    status = StatusBox(root)
    status.update_status("🔄 Waiting for scanner...", bg="black")

    # Start scanner loop in background thread
    threading.Thread(target=scanner_loop, args=(status, meetingId, meetingUrl, path), daemon=True).start()

    # Start Tk main loop
    root.mainloop()


if __name__ == "__main__":
    main()
