import busio
import adafruit_tcs34725
import dropbox
from dropbox.files import WriteMode
from dropbox.exceptions import ApiError
import time
from datetime import datetime
import board

# TCS34725 sensor setup
i2c = busio.I2C(board.SCL, board.SDA)
sensor = adafruit_tcs34725.TCS34725(i2c)

# Dropbox OAuth credentials
APP_KEY = 'btrev7w2howunp5'
APP_SECRET = '8nzycspa5zbcx93'
REFRESH_TOKEN = 'Y4SC7o4HAJEAAAAAAAAAARexeisa1yRMrefvbSgo4ctOFM_3iKkZYjGX27eeHfeW'

# Connect to Dropbox using refresh token
dbx = dropbox.Dropbox(
    app_key=APP_KEY,
    app_secret=APP_SECRET,
    oauth2_refresh_token=REFRESH_TOKEN
)

# Function to check if the detected color is blue
def is_blue(color):
    r, g, b = color
    return b > r and b > g and b > 40  # Adjust threshold as needed

# Read initial sensor data
r, g, b = sensor.color_rgb_bytes

# If blue detected, upload flag and snapshot (only once each)
if is_blue((r, g, b)):
    try:
        flag_filename = "/E2CRIMSON_EXP_OBS.txt"
        snapshot_filename = "/E2CRIMSON_RGB_Snapshot.txt"

        # --- FLAG FILE: create only once ---
        flag_exists = False
        try:
            dbx.files_get_metadata(flag_filename)
            flag_exists = True
            print("⚠️ Flag file already exists in Dropbox. Skipping creation.")
        except ApiError as e:
            if isinstance(e.error, dropbox.files.GetMetadataError) and e.error.is_path() and e.error.get_path().is_not_found():
                flag_exists = False
            else:
                raise e

        if not flag_exists:
            human_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            flag_content = f"E2 Crimson expression observed at {human_time}"
            dbx.files_upload(flag_content.encode(), flag_filename, mode=WriteMode('add'))
            print("✅ E2CRIMSON_EXP_OBS.txt uploaded to Dropbox")

        # --- SNAPSHOT FILE: create only once ---
        snapshot_exists = False
        try:
            dbx.files_get_metadata(snapshot_filename)
            snapshot_exists = True
            print("⚠️ Snapshot already exists in Dropbox. Skipping creation.")
        except ApiError as e:
            if isinstance(e.error, dropbox.files.GetMetadataError) and e.error.is_path() and e.error.get_path().is_not_found():
                snapshot_exists = False
            else:
                raise e

        if not snapshot_exists:
            snapshot = []
            r_total, g_total, b_total = 0, 0, 0
            start_time = time.time()

            while time.time() - start_time < 10:
                r, g, b = sensor.color_rgb_bytes
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                snapshot.append(f"{timestamp} - R:{r} G:{g} B:{b}")
                r_total += r
                g_total += g
                b_total += b
                time.sleep(1)

            # Calculate averages
            count = len(snapshot)
            avg_r = r_total // count
            avg_g = g_total // count
            avg_b = b_total // count

            # Prepare snapshot content
            snapshot_content = "\n".join(snapshot)
            snapshot_content += f"\n\nAverage RGB over 10 seconds: R:{avg_r} G:{avg_g} B:{avg_b}"

            # Upload snapshot file
            dbx.files_upload(snapshot_content.encode(), snapshot_filename, mode=WriteMode('add'))
            print(f"📁 Snapshot uploaded to Dropbox as {snapshot_filename}")

    except Exception as e:
        with open('/home/pi/dropbox_error.log', 'a') as f:
            f.write(f"[{datetime.now()}] Dropbox error: {str(e)}\n")
        print("❌ Dropbox operation failed:", e)
