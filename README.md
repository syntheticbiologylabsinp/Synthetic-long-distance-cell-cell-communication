# Synthetic-long-distance-cell-cell-communication
This repository contains the code used in the project synthetic long-distance cell-cell communication

The code named rgb_snapshots.py has been used in Node 1 for sampling of 10 RGB data each second with date-time stamp for 10 seconds and also gives a mean RGB value at the end. The code was executed every 30 minutes via Cron. 

The code named RGB_FLAG_DROPBOX_UPLOADER.py has been used in Node 1. This code allows the RGB sensor to collect RGB data from a surface and if it finds the value of B>40, the code creates a flag file in Dropbox along a text file containing 10 RGB values collected by the sensor for 10 seconds and a mean of the 10 values. If the sensor's collected RGB value does not satisfy the threshold set by the user, no flagfile or text file containing RGB values is created. The Raspberry Pi was programmed to execute this code every minute via Cron. 

The code relay_scan_dropbox.py has been used in Node 2. The code when executed scans for the flag file created by Node 1. In the absence of the flag file, the code doesn't do anything. When the flag file is found, the relay is switched on by allowing current to flow to the GPIO pin of th Raspberry Pi to which the relay has been wired. When the relay is switched on, a file mentioning the switching on of the relay is created in Dropbox with date-time stamp. This code is also executed every minute via Cron. 
