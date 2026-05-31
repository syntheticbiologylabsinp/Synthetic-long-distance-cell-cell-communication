#!/usr/bin/env python3

import dropbox
import RPi.GPIO as GPIO
from datetime import datetime
import time

# Dropbox OAuth credentials
APP_KEY = 'btrev7w2howunp5'
APP_SECRET = '8nzycspa5zbcx93'
REFRESH_TOKEN = 'Y4SC7o4HAJEAAAAAAAAAARexeisa1yRMrefvbSgo4ctOFM_3iKkZYjGX27eeHfeW'

dbx = dropbox.Dropbox(
    app_key=APP_KEY,
    app_secret=APP_SECRET,
    oauth2_refresh_token=REFRESH_TOKEN
)

# Files in Dropbox HOME (root)
relay_flag_file = '/E2CRIMSON_EXP_OBS.txt'        # must exist to switch relay ON
timestamp_file = '/BLUE_LIGHT_SWITCHED_ON.txt'    # created once when relay first turns ON

# Relay pin setup (active LOW relay)
RELAY_PIN = 17
GPIO.setmode(GPIO.BCM)
GPIO.setup(RELAY_PIN, GPIO.OUT)
GPIO.output(RELAY_PIN, GPIO.HIGH)  # OFF initially (HIGH = OFF for active LOW relay)


relay_on = False

def upload_timestamp_once(path):
    """Upload timestamp file only if it doesn't already exist in Dropbox root."""
    try:
        dbx.files_get_metadata(path)
        print("Timestamp file already exists, skipping.")
    except dropbox.exceptions.ApiError:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        content = f"Blue Light switched ON at {now_str}".encode('utf-8')
        dbx.files_upload(content, path, mode=dropbox.files.WriteMode.add)
        print("Timestamp file created in Dropbox root.")

def control_relay():
    global relay_on
    if relay_on:
        # Relay already ON → keep it ON permanently
        GPIO.output(RELAY_PIN, GPIO.LOW)
        return

    try:
        dbx.files_get_metadata(relay_flag_file)
        # Relay flag file exists → turn relay ON once
        GPIO.output(RELAY_PIN, GPIO.LOW)  # ON (active LOW)
        relay_on = True
        upload_timestamp_once(timestamp_file)
        print("Relay switched ON and timestamp file handled.")
    except dropbox.exceptions.ApiError:
        # If relay never turned ON yet, leave it OFF
        if not relay_on:
            GPIO.output(RELAY_PIN, GPIO.HIGH)
            print("Relay flag file not found, relay OFF.")
    except Exception as e:
        print("Network error or other issue:", e)

# Main loop: check Dropbox periodically
try:
    while True:
        control_relay()
        time.sleep(10)  # check every 10 seconds
except KeyboardInterrupt:
    GPIO.cleanup()

