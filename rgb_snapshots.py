import board
import busio
import adafruit_tcs34725
import dropbox
from dropbox.files import WriteMode
import time
from datetime import datetime

# I2C setup
i2c = busio.I2C(board.SCL, board.SDA)


while not i2c.try_lock():
    pass

devices = i2c.scan()
i2c.unlock()

if 0x29 not in devices:
    print("❌ TCS34725 sensor not detected at address 0x29")
    exit(1)

# Sensor
sensor = adafruit_tcs34725.TCS34725(i2c)

# Dropbox OAuth credentials
APP_KEY = 'btrev7w2howunp5'
APP_SECRET = '8nzycspa5zbcx93'
REFRESH_TOKEN = 'Y4SC7o4HAJEAAAAAAAAAARexeisa1yRMrefvbSgo4ctOFM_3iKkZYjGX27eeHfeW'

# Refresh token for dropbox
dbx = dropbox.Dropbox(
    app_key=APP_KEY,
    app_secret=APP_SECRET,
    oauth2_refresh_token=REFRESH_TOKEN
)

# Collect RGB values for 10 seconds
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

# Prepare content
content = "\n".join(snapshot)
content += f"\n\nAverage RGB over 10 seconds: R:{avg_r} G:{avg_g} B:{avg_b}"

# Generation of timestamped filename
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
local_path = f"/home/abhishek/rgb_logs/RGB_Snapshot_{timestamp}.txt"
dropbox_folder = "/RGB_Snapshots"
dropbox_path = f"{dropbox_folder}/RGB_Snapshot_{timestamp}.txt"

# Save locally
try:
    with open(local_path, 'w') as f:
        f.write(content)
    print(f"📁 Snapshot saved locally at {local_path}")
except Exception as e:
    with open('/home/abhishek/dropbox_error.log', 'a') as f:
        f.write(f"Local save error: {str(e)}\n")

# Upload to Dropbox folder
try:
    dbx.files_upload(content.encode(), dropbox_path, mode=WriteMode('overwrite'))
    print(f"☁️ Snapshot uploaded to Dropbox folder: {dropbox_path}")
except Exception as e:
    with open('/home/abhishek/dropbox_error.log', 'a') as f:
        f.write(f"Dropbox upload error: {str(e)}\n")
